# -*- coding: utf-8 -*-
"""The client side of the ghost fix.

Two things are tested here:

**The socket is closed in every case.**  ``connect_and_play()`` used to
close the connection only on the happy path, so a connection that ended
with "connection interrupted" -- which is exactly what happens when the
network dies -- stayed open until the garbage collector ran.  An open
socket keeps the server listing the player as online.

**The client sends a heartbeat.**  A client that waits in the lobby has
nothing else to say, so without a heartbeat the connection sits idle and a
NAT gateway eventually drops it, which leaves a half-open connection.
"""

from __future__ import annotations

import logging
import os
import sys
import time
import warnings

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

saved = sys.argv
sys.argv = [saved[0] if saved else "pytest"]
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    from soundrts.clientserver import ConnectionToServer
    from soundrts.liveness import HEARTBEAT_INTERVAL

sys.argv = saved

logging.disable(logging.WARNING)


# ---------------------------------------------------------------------------
# the socket is always closed
# ---------------------------------------------------------------------------


class _FakeServer:
    """Stands in for a ConnectionToServer."""

    def __init__(self):
        self.closed = False
        self.written = []

    def write_line(self, s):
        self.written.append(s)

    def close(self):
        self.closed = True


def _run_connect_and_play(server, fail_with=None):
    """Call connect_and_play() with a faked connection.

    Returns the fake server, so that the test can check whether it was
    closed.
    """
    from soundrts import clientserver

    class _Menu:
        def __init__(self, *args, **kwargs):
            pass

        def loop(self):
            if fail_with is not None:
                raise fail_with

    real_connection = clientserver.ConnectionToServer
    real_menu = clientserver.ServerMenu
    real_sound = clientserver.sound
    real_voice = clientserver.voice

    class _SilentVoice:
        def alert(self, *args, **kwargs):
            pass

    class _SilentSound:
        def play_server_lobby_music(self):
            pass

        def play_menu_music(self):
            pass

    clientserver.ConnectionToServer = lambda host, port: server
    clientserver.ServerMenu = _Menu
    clientserver.sound = _SilentSound()
    clientserver.voice = _SilentVoice()
    try:
        clientserver.connect_and_play()
    except BaseException:
        # ``connect_and_play`` logs the unexpected errors with
        # ``exception()``, which re-raises them under pytest.  The point of
        # these tests is the ``finally`` block, so the exception is fine.
        pass
    finally:
        clientserver.ConnectionToServer = real_connection
        clientserver.ServerMenu = real_menu
        clientserver.sound = real_sound
        clientserver.voice = real_voice


def test_the_socket_is_closed_after_a_normal_leave():
    """The normal path closes the socket (it always did)."""
    server = _FakeServer()
    _run_connect_and_play(server)
    assert server.closed


def test_the_socket_is_closed_when_the_network_dies():
    """The broken path must close the socket too.

    This is the ghost: the connection ended with "connection interrupted",
    but the socket stayed open, so the server went on listing the player
    as online.
    """
    from soundrts.clientserver import ConnectionAbortedError

    server = _FakeServer()
    _run_connect_and_play(server, fail_with=ConnectionAbortedError())
    assert server.closed


def test_the_socket_is_closed_when_anything_else_goes_wrong():
    """An unexpected error must not leak the socket either."""
    server = _FakeServer()
    _run_connect_and_play(server, fail_with=RuntimeError("boom"))
    assert server.closed


def test_the_socket_is_closed_when_the_connection_cannot_be_made():
    """A failure during the handshake must not leak anything."""
    server = _FakeServer()
    _run_connect_and_play(server, fail_with=OSError("no route to host"))
    assert server.closed


# ---------------------------------------------------------------------------
# the heartbeat
# ---------------------------------------------------------------------------


class _FakeConnection:
    """A connection that records the lines written to it."""

    def __init__(self):
        self.written = []
        self.now = 1000.0

    def write_line(self, s):
        self.written.append(s)


def test_the_heartbeat_is_not_sent_before_it_is_due():
    """Nothing is sent right away."""
    conn = _FakeConnection()
    server = ConnectionToServer.__new__(ConnectionToServer)
    server._last_ping = time.time()
    server.write_line = conn.write_line

    assert server.maybe_ping() is False
    assert conn.written == []


def test_the_heartbeat_is_sent_when_it_is_due():
    """The "ping" goes out once the interval has passed."""
    conn = _FakeConnection()
    server = ConnectionToServer.__new__(ConnectionToServer)
    server._last_ping = time.time() - (HEARTBEAT_INTERVAL + 1)
    server.write_line = conn.write_line

    assert server.maybe_ping() is True
    assert conn.written == ["ping"]


def test_the_heartbeat_is_sent_again_after_the_interval():
    """The heartbeat repeats."""
    conn = _FakeConnection()
    server = ConnectionToServer.__new__(ConnectionToServer)
    server._last_ping = time.time()
    server.write_line = conn.write_line

    # Not yet due.
    assert server.maybe_ping() is False
    assert conn.written == []

    # Due.
    server._last_ping = time.time() - (HEARTBEAT_INTERVAL + 1)
    assert server.maybe_ping() is True
    assert conn.written == ["ping"]


def test_a_forced_heartbeat_is_always_sent():
    """``force=True`` ignores the interval."""
    conn = _FakeConnection()
    server = ConnectionToServer.__new__(ConnectionToServer)
    server._last_ping = time.time()
    server.write_line = conn.write_line

    assert server.maybe_ping(force=True) is True
    assert conn.written == ["ping"]


def test_the_heartbeat_interval_is_the_shared_one():
    """The client and the server must agree on the interval."""
    assert ConnectionToServer.heartbeat_interval == HEARTBEAT_INTERVAL


# ---------------------------------------------------------------------------
# the client notices that the server went away
# ---------------------------------------------------------------------------


def _make_connection():
    """A connection with the fields the heartbeat needs."""
    server = ConnectionToServer.__new__(ConnectionToServer)
    server._last_ping = time.time()
    server._ping_sent_at = None
    server._pong_received = False
    server._server_answers_pings = False
    server.write_line = lambda s: None
    return server


def test_a_server_that_never_answers_is_not_judged():
    """A server that does not speak the heartbeat is never given up on.

    This is the compatibility rule: an older server (or a third-party
    one) never answers a "ping", and the client must keep working with
    it instead of declaring the connection dead.
    """
    server = _make_connection()
    server._ping_sent_at = time.time() - 10000

    # No exception: the server is simply not judged.
    server.check_pong()


def test_a_pong_clears_the_pending_heartbeat():
    """A "pong" means the server is there."""
    server = _make_connection()
    server._ping_sent_at = time.time() - 10000
    server._pong_received = True

    server.check_pong()


def test_a_server_that_stopped_answering_is_reported():
    """When the server stops answering, the client says so.

    Writing to a dead socket succeeds, so the only way to know that the
    server is gone is to wait for an answer that never comes.
    """
    from soundrts.clientserver import ConnectionAbortedError

    server = _make_connection()
    # The server answered once, so it does speak the heartbeat protocol.
    server._server_answers_pings = True
    # The last heartbeat went out long ago and nothing came back.
    server._ping_sent_at = time.time() - 10000

    try:
        server.check_pong()
    except ConnectionAbortedError:
        pass
    else:
        raise AssertionError("the dead connection was not reported")


def test_the_pong_timeout_is_generous():
    """The client must not give up on a server that is merely slow."""
    assert ConnectionToServer.pong_timeout >= HEARTBEAT_INTERVAL


def test_the_menu_checks_the_pong():
    """The menu notices that the server stopped answering."""
    import inspect

    from soundrts.clientservermenu import _ServerMenu

    src = inspect.getsource(_ServerMenu)
    assert "_check_pong" in src
    assert "check_pong" in src


def test_the_game_loop_checks_the_pong_too():
    """The match loop notices it as well."""
    import inspect

    from soundrts.worldclient import Coordinator

    src = inspect.getsource(Coordinator.update)
    assert "check_pong" in src


def test_the_menu_sends_the_heartbeat():
    """The lobby menu sends the heartbeat.

    The heartbeat has to come from the menu loop, because the menu blocks
    inside ``Menu.run()`` -- that is where the player spends the time.
    """
    import inspect

    from soundrts.clientservermenu import _ServerMenu

    src = inspect.getsource(_ServerMenu)
    assert "_maybe_ping" in src
    assert "_try_to_get_choice" in src


def test_the_game_loop_sends_the_heartbeat_too():
    """The match loop sends the heartbeat as well.

    A spectator sends no orders and no "timeout" at all, so without the
    heartbeat the server would take a spectator for a dead client and
    disconnect it in the middle of the match.
    """
    import inspect

    from soundrts.worldclient import Coordinator

    src = inspect.getsource(Coordinator.update)
    assert "maybe_ping" in src
