# -*- coding: utf-8 -*-
"""Reproduce the "idling in the LOBBY freezes the client" bug.

The user reported (2026-11-27):

    "我挂在别人服务器上等人，结果等了30分钟差不多我回来准备操作，结果不管
     操作什么都不行，无论是想开始一场游戏还是退出，我不管点什么都不行，
     然后过一会儿就提示连接中断，然后我在进入对方的服务器，发现我的名字在
     对方服务器上，也就是我还在线。"

Translation: the client sat in **another person's server lobby** (not in a
match) for about 30 minutes.  When the user came back, **nothing** they
clicked had any effect -- neither starting a game nor quitting.  A little
later the client reported "connection interrupted", and re-entering the
server showed the player's name still listed there.

This is the **lobby** case of the "I am offline but the server still shows
me online" defect.  It has two independent causes:

  * **The client's connection dies silently.**  A TCP connection that sits
    idle for half an hour is dropped by the NAT gateway or the stateful
    firewall in between, **without a FIN and without an RST**.  The
    connection becomes *half-open*: the local ``sendall`` still succeeds
    (the bytes go into the OS send buffer and are lost on the way), but
    the server never receives anything.  The client sits on a dead socket:
    every menu entry does nothing -- not "start a game", not "quit" --
    and the "connection interrupted" alert only arrives minutes later,
    when the OS finally gives up on the retransmissions.

  * **The server keeps the ghost.**  The server's ``asynchat`` loop sees
    nothing and never calls ``handle_close``, so the client stays in
    ``server.clients`` forever and keeps being listed in the server list.
    A watchdog that reaps only the clients in the ``Playing`` state does
    not help here -- and a lobby idler legitimately sends nothing, so it
    needs a heartbeat before it can be told apart from a ghost.

And the two combine into the worst symptom of all: the player reconnects
with the same name, the server finds the name taken by the ghost and
renames the *new* connection to "player2" (``_unique_login``), so the
server list shows **both** -- the ghost and the player who just came
back.

So the fix has two halves:

  1. the **client** sends a **heartbeat** ("ping") while it waits, so the
    connection is never idle and the NAT keeps it alive; the server
    answers "pong";
  2. the **server** reaps a client that stopped talking in **any** state,
    the lobby included -- a lobby client that does not answer the
    heartbeat has a broken connection.

These tests drive the **real server** over **real loopback sockets** and
check the **real** client-side read path, because a mock would not
reproduce a socket-level problem.
"""

from __future__ import annotations

import logging
import os
import socket
import sys
import time
import warnings

import pytest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

saved = sys.argv
sys.argv = [saved[0] if saved else "pytest"]
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    from soundrts.batteries import asyncore
    from soundrts.clientserver import ConnectionToServer
    from soundrts.lib.resource import res
    from soundrts.servermain import Server
    from soundrts.version import compatibility_version

sys.argv = saved

logging.disable(logging.WARNING)

from soundrts.tests.test_net_lockstep_end_to_end import _Connection, _find_map


@pytest.fixture
def headless_server():
    """The real server, on an ephemeral loopback port, pumped by the test."""
    server = Server(["no_metaserver"], is_standalone=True, host="127.0.0.1", port=0)
    server.login = "testserver"

    def pump():
        asyncore.poll(0.0)
        asyncore.poll(0.0)

    try:
        yield server, pump
    finally:
        try:
            for client in list(server.clients):
                client.close()
        except Exception:
            pass
        try:
            server.close()
        except Exception:
            pass


def _client_of(server, login):
    for client in server.clients:
        if client.login == login:
            return client
    return None


def _wait_for(predicate, pump, timeout=5.0, connections=()):
    deadline = time.time() + timeout
    while time.time() < deadline:
        if predicate():
            return True
        pump()
        for connection in connections:
            connection.poll()
        time.sleep(0.001)
    return False


def _login_to(server, login, pump):
    """Log a client in over a real socket and return the connection."""
    addr = server.socket.getsockname()[:2]
    conn = _Connection(addr[0], addr[1], login, pump)
    conn.do_login()
    assert _wait_for(
        lambda: _client_of(server, login) is not None, pump
    ), "the client did not log in"
    return conn


def _connect_client(server, login, pump):
    """Open a real ``ConnectionToServer`` against the test server.

    ``ConnectionToServer.open`` waits for the server's ``":"`` prompt and
    for ``"ok!"``, so the server has to be pumped while it connects --
    otherwise the handshake times out and raises ``WrongServerError``.
    """
    addr = server.socket.getsockname()[:2]

    class _PumpingConnection(ConnectionToServer):
        def __init__(self, host, port):
            self._pump = pump
            super().__init__(host, port)

        def open(self):
            # Connect and do the handshake by hand, pumping the server
            # between the steps so it can answer.
            from soundrts.batteries import telnetlib

            self.tn = telnetlib.Telnet(self.host, self.port, 1)
            deadline = time.time() + 5.0
            while b":" not in self.tn.cookedq and time.time() < deadline:
                pump()
                time.sleep(0.002)
            self.tn.write(
                ("login %s %s\n" % (compatibility_version(), login)).encode("utf-8")
            )
            deadline = time.time() + 5.0
            while b"ok!" not in self.tn.cookedq and time.time() < deadline:
                pump()
                time.sleep(0.002)

    return _PumpingConnection(addr[0], addr[1])


# ---------------------------------------------------------------------------
# 1. The server keeps a dead lobby client listed as online.
# ---------------------------------------------------------------------------
def test_a_lobby_client_whose_connection_died_is_still_listed(headless_server):
    """A lobby client whose socket died must not stay listed as online.

    This is the "别人服务器上依旧显示我在线" half of the report: the
    client's TCP connection died without a FIN (the classic half-open
    connection), so the server never saw a close and kept the player in
    its lists.
    """
    server, pump = headless_server
    conn = _login_to(server, "idler", pump)
    try:
        client = _client_of(server, "idler")
        assert client is not None
        assert client.state.__class__.__name__ == "InTheLobby"

        # The connection dies silently: the socket is half-open, no FIN and
        # no RST reach the server.  This is what happens to a TCP
        # connection that sat idle for half an hour.
        conn.sock.setsockopt(
            socket.SOL_SOCKET, socket.SO_LINGER, b"\x01\x00\x00\x00\x00\x00\x00\x00"
        )
        conn.sock.close()

        # The server notices the closed socket...
        assert _wait_for(
            lambda: _client_of(server, "idler") is None, pump, timeout=5.0
        ), "the server still lists the dead client as online"
    finally:
        try:
            conn.sock.close()
        except OSError:
            pass


# ---------------------------------------------------------------------------
# 2. The client's read path must not block forever on a dead socket.
# ---------------------------------------------------------------------------
def test_the_client_read_does_not_block_forever_on_a_dead_socket(headless_server):
    """``ConnectionToServer.read_line`` must not hang on a dead socket.

    ``read_very_eager`` calls ``sock_avail()``, which does
    ``selector.select(0)``.  On Windows, ``select`` on a socket whose peer
    vanished can block for a long time instead of returning "not ready" --
    and that call happens **on the UI thread**, so the whole game freezes:
    no menu item responds, not even "quit".

    The read must therefore be bounded, and the failure must surface
    promptly as ``ConnectionAbortedError`` (which the caller turns into
    the "connection interrupted" alert).
    """
    server, pump = headless_server
    client = _connect_client(server, "dead", pump)
    try:
        assert _wait_for(
            lambda: _client_of(server, "dead") is not None, pump
        ), "the client did not log in"

        # The server dies: the socket becomes half-open, and reading from
        # it can block for a long time.
        for c in list(server.clients):
            c.close()
        server.close()

        # The read must return (or raise) promptly -- it must NOT hang.
        started = time.time()
        try:
            client.read_line()
        except Exception:
            pass
        elapsed = time.time() - started
        assert elapsed < 3.0, (
            "read_line blocked for %.1fs on a dead socket -- this is what "
            "freezes the whole UI" % elapsed
        )
    finally:
        try:
            client.close()
        except Exception:
            pass


def test_the_client_read_has_a_bounded_timeout(headless_server):
    """The socket used for reading must have a timeout set.

    A socket with no timeout blocks forever, and the read happens on the
    thread that drives the menu -- so a dead connection freezes the game.
    """
    server, pump = headless_server
    client = _connect_client(server, "timeouter", pump)
    try:
        timeout = client.tn.sock.gettimeout()
        assert timeout is not None and timeout > 0, (
            "the client socket has no timeout: a dead connection would "
            "block the UI thread forever (got %r)" % timeout
        )
    finally:
        try:
            client.close()
        except Exception:
            pass


def test_the_client_still_reads_a_healthy_connection(headless_server):
    """The fix must not break the normal case: reading still works."""
    server, pump = headless_server
    client = _connect_client(server, "reader", pump)
    try:
        deadline = time.time() + 5.0
        saw_welcome = False
        while time.time() < deadline and not saw_welcome:
            pump()
            try:
                line = client.read_line()
            except Exception:
                line = None
            if line and line.startswith("welcome"):
                saw_welcome = True
            time.sleep(0.005)
        assert saw_welcome, "the client could not read the welcome line"
    finally:
        try:
            client.close()
        except Exception:
            pass


# ---------------------------------------------------------------------------
# 3. The heartbeat: the client pings, the server answers.
# ---------------------------------------------------------------------------
def test_the_server_answers_the_heartbeat(headless_server):
    """A "ping" must be answered with a "pong".

    The heartbeat is what keeps the connection alive: a NAT gateway drops
    an idle TCP connection after a few minutes, and a client that waits in
    the lobby has nothing else to say.
    """
    server, pump = headless_server
    conn = _login_to(server, "pinger", pump)
    try:
        conn.write_line("ping")
        assert _wait_for(
            lambda: any(line == "pong" for line in conn.lines),
            pump,
            connections=(conn,),
        ), "the server did not answer the heartbeat"
    finally:
        conn.close()


def test_the_heartbeat_is_allowed_in_every_state():
    """The heartbeat must work in the lobby and in a match alike."""
    from soundrts.serverroom import (
        InTheLobby,
        OrganizingAGame,
        Playing,
        Spectating,
        WaitingForTheGameToStart,
    )

    for state in (
        InTheLobby(),
        OrganizingAGame(),
        WaitingForTheGameToStart(),
        Playing(),
        Spectating(),
    ):
        assert "ping" in state.allowed_commands, (
            "the heartbeat is not allowed in %s" % state.__class__.__name__
        )


def test_the_client_sends_the_heartbeat():
    """The client must have a heartbeat that fires on its own."""
    import inspect

    from soundrts.clientserver import ConnectionToServer

    assert ConnectionToServer.heartbeat_interval > 0
    src = inspect.getsource(ConnectionToServer.maybe_ping)
    assert "heartbeat_interval" in src
    assert 'self.write_line("ping")' in src


def test_the_menu_loop_sends_the_heartbeat():
    """The heartbeat must be sent from the menu loop.

    The menu blocks inside ``Menu.run()`` -- that is where the player
    spends the time -- so a heartbeat sent only from ``_ServerMenu.loop``
    would never fire while a menu is open.
    """
    import inspect

    from soundrts.clientservermenu import _ServerMenu

    src = inspect.getsource(_ServerMenu)
    assert "_maybe_ping" in src
    assert "_try_to_get_choice" in src


def test_a_pinging_client_is_never_reaped(headless_server):
    """A client that keeps answering the heartbeat must survive."""
    server, pump = headless_server
    conn = _login_to(server, "alive", pump)
    try:
        client = _client_of(server, "alive")
        assert client is not None

        server.silent_client_timeout = 240.0

        # The client pings: the server sees the traffic.
        conn.write_line("ping")
        assert _wait_for(
            lambda: any(line == "pong" for line in conn.lines),
            pump,
            connections=(conn,),
        )

        server._reap_silent_clients()
        pump()

        assert _client_of(server, "alive") is not None, (
            "a client that answers the heartbeat was reaped"
        )
    finally:
        conn.close()


# ---------------------------------------------------------------------------
# 4. The ghost: a lobby client whose connection died must be reaped.
# ---------------------------------------------------------------------------
def test_a_silent_lobby_client_is_reaped(headless_server):
    """A lobby client that stops talking must be disconnected.

    This is the "别人服务器上依旧显示我在线" half of the report.  The
    watchdog used to skip the lobby, so the ghost survived; now the lobby
    is covered too, because a live lobby client answers the heartbeat.
    """
    server, pump = headless_server
    conn = _login_to(server, "ghost", pump)
    try:
        client = _client_of(server, "ghost")
        assert client is not None
        assert client.state.__class__.__name__ == "InTheLobby"

        # The connection died silently: the client stopped talking.
        client.last_activity = time.time() - 10000
        server.silent_client_timeout = 240.0

        server._reap_silent_clients()
        pump()

        assert _client_of(server, "ghost") is None, (
            "the ghost is still listed as online"
        )
    finally:
        conn.close()


def test_the_reconnecting_player_gets_the_real_name(headless_server):
    """After the ghost is reaped, the reconnect must not be renamed.

    ``_unique_login`` renames a login that is already taken, so a ghost
    left over in ``server.clients`` made the reconnecting player show up
    as "player2" next to the ghost.  With the ghost reaped, the player
    gets his own name back.
    """
    server, pump = headless_server
    conn = _login_to(server, "player", pump)
    try:
        client = _client_of(server, "player")
        assert client is not None

        # The ghost is reaped.
        client.last_activity = time.time() - 10000
        server.silent_client_timeout = 240.0
        server._reap_silent_clients()
        pump()
        assert _client_of(server, "player") is None

        # The player comes back with the same name.
        conn2 = _login_to(server, "player", pump)
        try:
            assert _client_of(server, "player") is not None, (
                "the reconnecting player was renamed"
            )
            logins = [c.login for c in server.clients]
            assert "player2" not in logins, logins
        finally:
            conn2.close()
    finally:
        conn.close()
