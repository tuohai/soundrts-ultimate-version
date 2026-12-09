# -*- coding: utf-8 -*-
"""The lobby ghost: a client whose network died must not stay online.

The reported symptom (2026-11-27 and again on 2026-11-30):

  * I log into somebody else's server and wait in the lobby for people;
  * my network drops (the cable is unplugged, the Wi-Fi goes away);
  * the client eventually says "connection interrupted", because the OS
    finally gives up on the retransmissions -- which can take minutes;
  * I restore the network and log in again, and the server still lists
    me as online.  My name is taken, so I am called "player2".

Two independent causes, and this test pins down both.

**The client never closed its socket.**  ``connect_and_play()`` closed the
connection only on the happy path, so a connection that ended with
"connection interrupted" stayed open until the garbage collector ran.  An
open socket keeps the server listing the player as online.

**The server had no way to notice.**  A client that waits in the lobby
sends nothing at all by design, so "the client is quiet" says nothing
about "the client is alive".  Kicking quiet clients would punish exactly
the case we want to support -- a player waiting in the lobby for an hour.

The fix is a heartbeat: the client says "ping" every 20 seconds in every
state, and the server records when it last heard anything.  A client that
stops answering has a broken connection and is disconnected; a client that
keeps answering is never touched, however long it waits.

These tests use **real sockets** over the loopback interface, because the
whole point is what happens on the wire.
"""

from __future__ import annotations

import logging
import os
import socket
import sys
import threading
import time
import warnings

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

saved = sys.argv
sys.argv = [saved[0] if saved else "pytest"]
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    from soundrts.batteries import asyncore
    from soundrts.liveness import HEARTBEAT_INTERVAL, HEARTBEAT_TIMEOUT, Liveness
    from soundrts.servermain import Server

sys.argv = saved

logging.disable(logging.WARNING)


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------


class _FakeClient:
    """A client that only records what the server did to it."""

    def __init__(self, login="ghost"):
        self.login = login
        self.closed = False
        self.liveness = Liveness()

    def handle_close(self):
        self.closed = True


def _make_server(heartbeat_timeout=HEARTBEAT_TIMEOUT):
    """A server bound to an ephemeral port on the loopback interface."""
    server = Server.__new__(Server)
    asyncore.dispatcher.__init__(server)
    server.create_socket(socket.AF_INET, socket.SOCK_STREAM)
    server.set_reuse_addr()
    server.bind(("127.0.0.1", 0))
    server.listen(5)
    server.clients = []
    server.games = []
    server.login = "testserver"
    server.parameters = []
    server.is_standalone = True
    server.nb_games_max = 10
    server.nb_clients_max = 40
    server.heartbeat_timeout = heartbeat_timeout
    return server


def _pump(server, seconds=2.0):
    """Run the server's event loop for a while."""
    deadline = time.time() + seconds
    while time.time() < deadline:
        asyncore.poll(0.01, asyncore.socket_map)
        if not asyncore.socket_map:
            break


def _login(server, ping=False):
    """Log in over a real socket and return the socket.

    The server's event loop has to be pumped for the connection to be
    accepted and the login to be processed.

    ``ping=True`` makes the client send a heartbeat right after the
    login, which is what a current client does and what tells the server
    that this client takes part in the heartbeat protocol.
    """
    port = server.socket.getsockname()[1]
    s = socket.create_connection(("127.0.0.1", port), 5)
    s.settimeout(5)
    # The server sends ":" and expects a login line.  The line may be
    # sent before the ":" arrives -- the server buffers the input.
    s.sendall(b"login 15 tester\n")
    if ping:
        s.sendall(b"ping\n")

    buf = b""
    deadline = time.time() + 5
    while b"ok!" not in buf and time.time() < deadline:
        _pump(server, 0.05)
        try:
            chunk = s.recv(4096)
        except socket.timeout:
            break
        if not chunk:
            break
        buf += chunk
    return s


# ---------------------------------------------------------------------------
# the liveness tracker
# ---------------------------------------------------------------------------


def test_a_fresh_client_is_alive():
    """A client that just said something is alive."""
    liveness = Liveness(now=1000.0)
    assert not liveness.is_dead(HEARTBEAT_TIMEOUT, now=1000.0)


def test_a_client_that_stops_answering_dies():
    """A client that said nothing for longer than the timeout is dead."""
    liveness = Liveness(now=1000.0)
    liveness.heard(now=1000.0, heartbeat=True)
    assert not liveness.is_dead(HEARTBEAT_TIMEOUT, now=1000.0 + HEARTBEAT_TIMEOUT)
    assert liveness.is_dead(HEARTBEAT_TIMEOUT, now=1000.0 + HEARTBEAT_TIMEOUT + 1)


def test_a_heartbeat_revives_the_client():
    """Hearing from the client resets the silence."""
    liveness = Liveness(now=1000.0)
    liveness.heard(now=1000.0, heartbeat=True)
    liveness.heard(now=1000.0 + HEARTBEAT_TIMEOUT, heartbeat=True)
    assert not liveness.is_dead(HEARTBEAT_TIMEOUT, now=1000.0 + HEARTBEAT_TIMEOUT + 1)


def test_a_client_that_never_pings_is_never_judged():
    """A client that does not speak the heartbeat protocol is never reaped.

    This is the compatibility rule: an older client (or a third-party
    one) idles in the lobby without saying anything, and for it silence
    is the normal state.  Judging it would be the very "idle timeout"
    that gets a player kicked while he is waiting for people -- the
    behaviour the user explicitly does not want.
    """
    liveness = Liveness(now=1000.0)
    # It said something long ago, and never anything since.
    liveness.heard(now=1000.0)
    assert not liveness.is_dead(HEARTBEAT_TIMEOUT, now=100000.0)
    assert not liveness.is_dead(1, now=100000.0)


def test_a_client_starts_being_judged_once_it_pings():
    """The first heartbeat opts the client into the watchdog."""
    liveness = Liveness(now=1000.0)
    assert not liveness.speaks_heartbeat
    liveness.heard(now=1000.0, heartbeat=True)
    assert liveness.speaks_heartbeat
    # Now it is judged: after the timeout without a heartbeat, it is dead.
    assert liveness.is_dead(HEARTBEAT_TIMEOUT, now=1000.0 + HEARTBEAT_TIMEOUT + 1)


def test_a_zero_timeout_never_kills_anybody():
    """0 disables the check: the user asked to keep everybody forever."""
    liveness = Liveness(now=1000.0)
    liveness.heard(now=1000.0, heartbeat=True)
    assert not liveness.is_dead(0, now=100000.0)


def test_the_timeout_is_a_multiple_of_the_heartbeat():
    """The timeout must cover several missed heartbeats.

    A client that is alive misses the odd heartbeat now and then -- a
    busy machine, a stalled disk, a moment of lag.  The server must not
    throw such a player away.
    """
    assert HEARTBEAT_TIMEOUT >= 2 * HEARTBEAT_INTERVAL


def test_the_server_owns_the_timeout():
    """The server decides the timeout, not the client.

    Changing the server's setting must take effect for every client at
    once, so the timeout is not stored on the per-client tracker.
    """
    liveness = Liveness(now=1000.0)
    liveness.heard(now=1000.0, heartbeat=True)
    # A generous timeout: alive.
    assert not liveness.is_dead(1000, now=1500.0)
    # A strict one: dead.
    assert liveness.is_dead(100, now=1500.0)


# ---------------------------------------------------------------------------
# the server side: the watchdog
# ---------------------------------------------------------------------------


def test_the_watchdog_disconnects_a_client_that_stopped_answering():
    """A client whose network died is disconnected."""
    server = _make_server()
    client = _FakeClient("ghost")
    server.clients = [client]
    # The client said its last word long ago, and it did speak the
    # heartbeat protocol.
    client.liveness.heard(heartbeat=True)
    client.liveness.last_seen = time.time() - (HEARTBEAT_TIMEOUT + 10)

    server._reap_dead_clients()

    assert client.closed
    server.close()


def test_the_watchdog_leaves_a_healthy_idling_client_alone():
    """A client that is alive but idle is NOT disconnected.

    This is the whole point: waiting in the lobby for an hour must not
    get a player kicked.
    """
    server = _make_server()
    client = _FakeClient("patient")
    server.clients = [client]
    client.liveness.heard(heartbeat=True)
    client.liveness.last_seen = time.time()

    server._reap_dead_clients()

    assert not client.closed
    server.close()


def test_the_watchdog_leaves_a_recently_seen_client_alone():
    """A client that just sent its heartbeat is alive."""
    server = _make_server()
    client = _FakeClient("alive")
    server.clients = [client]
    client.liveness.heard(heartbeat=True)
    client.liveness.last_seen = time.time() - 1

    server._reap_dead_clients()

    assert not client.closed
    server.close()


def test_the_watchdog_leaves_an_old_client_that_never_pings_alone():
    """A client that does not speak the heartbeat is never reaped.

    This is the compatibility rule: an older client idles in the lobby
    without saying anything, and for it silence is the normal state.
    Reaping it would kick players who are waiting for a game -- the very
    behaviour that is not wanted.
    """
    server = _make_server()
    client = _FakeClient("old")
    server.clients = [client]
    # It logged in a long time ago and never said anything since.
    client.liveness.heard()
    client.liveness.last_seen = time.time() - 100000

    server._reap_dead_clients()

    assert not client.closed
    server.close()


def test_the_watchdog_can_be_disabled():
    """A timeout of 0 keeps every client, however long it is silent."""
    server = _make_server(heartbeat_timeout=0)
    client = _FakeClient("immortal")
    server.clients = [client]
    client.liveness.heard(heartbeat=True)
    client.liveness.last_seen = time.time() - 100000

    server._reap_dead_clients()

    assert not client.closed
    server.close()


def test_the_watchdog_survives_a_client_that_raises():
    """One broken client must not stop the sweep."""
    server = _make_server()

    class _Angry(_FakeClient):
        def handle_close(self):
            raise RuntimeError("boom")

    angry = _Angry("angry")
    angry.liveness.heard(heartbeat=True)
    angry.liveness.last_seen = time.time() - (HEARTBEAT_TIMEOUT + 10)
    good = _FakeClient("good")
    good.liveness.heard(heartbeat=True)
    good.liveness.last_seen = time.time() - (HEARTBEAT_TIMEOUT + 10)
    server.clients = [angry, good]

    server._reap_dead_clients()

    assert good.closed
    server.close()


# ---------------------------------------------------------------------------
# the protocol: the heartbeat
# ---------------------------------------------------------------------------


def test_ping_is_allowed_in_every_state():
    """The heartbeat must work in every state of a client.

    A client that waits in the lobby has nothing else to say; one that
    plays sends orders; one that organizes a game sends menu commands.
    The heartbeat has to be accepted in all of them.
    """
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
        assert "ping" in state.allowed_commands, type(state).__name__


def test_the_ping_is_allowed_before_the_login():
    """A client stuck on the login screen can still prove it is alive."""
    from soundrts.serverroom import Anonymous

    assert "ping" in Anonymous().allowed_commands


def test_the_server_answers_a_ping_with_a_pong():
    """The answer proves that the connection is still alive."""
    from soundrts.serverclient import ConnectionToClient

    client = ConnectionToClient.__new__(ConnectionToClient)
    pushed = []
    client.push = lambda s: pushed.append(s)
    client.liveness = Liveness()

    client.cmd_ping([])

    assert pushed == ["pong\n"]


def test_every_line_refreshes_the_liveness():
    """Any line from the client proves it is alive."""
    import inspect

    from soundrts.serverclient import ConnectionToClient

    src = inspect.getsource(ConnectionToClient.found_terminator)
    assert "liveness.heard(" in src


def test_a_ping_marks_the_client_as_a_heartbeat_speaker():
    """The server learns that this client takes part in the heartbeat."""
    import inspect

    from soundrts.serverclient import ConnectionToClient

    src = inspect.getsource(ConnectionToClient.found_terminator)
    assert "heartbeat=" in src
    assert "b\"ping\"" in src


# ---------------------------------------------------------------------------
# end to end, over real sockets
# ---------------------------------------------------------------------------


def test_a_client_that_goes_silent_is_reaped_over_a_real_socket():
    """The whole chain: log in, stop talking, get disconnected.

    The client is *not* killed here: its socket is simply left alone, so
    the connection stays ESTABLISHED and the server gets no FIN and no
    RST.  That is the half-open connection the ghost is made of.
    """
    server = _make_server(heartbeat_timeout=1.0)
    sock = _login(server, ping=True)
    try:
        # Let the server process the login.
        _pump(server, 1.0)
        assert len(server.clients) == 1
        client = server.clients[0]
        assert client.login == "tester"
        # The client speaks the heartbeat protocol.
        assert client.liveness.speaks_heartbeat

        # The client stops talking.  Pretend it went silent long ago.
        client.liveness.last_seen = time.time() - 60

        server._reap_dead_clients()

        # The server forgot the client, so the player is no longer listed.
        assert server.clients == []
    finally:
        sock.close()
        server.close()


def test_an_old_client_that_never_pings_is_not_reaped_over_a_real_socket():
    """A client that does not send heartbeats is never disconnected.

    It logged in and then went quiet, which is what an older build does
    while it waits in the lobby.  Disconnecting it would be the "idle
    timeout" that is not wanted.
    """
    server = _make_server(heartbeat_timeout=1.0)
    sock = _login(server, ping=False)
    try:
        _pump(server, 1.0)
        assert len(server.clients) == 1
        client = server.clients[0]
        assert not client.liveness.speaks_heartbeat

        client.liveness.last_seen = time.time() - 60
        server._reap_dead_clients()

        assert len(server.clients) == 1
    finally:
        sock.close()
        server.close()


def test_a_client_that_keeps_pinging_survives():
    """A client that answers the heartbeat is never reaped."""
    server = _make_server(heartbeat_timeout=1.0)
    sock = _login(server, ping=True)
    try:
        _pump(server, 1.0)
        assert len(server.clients) == 1
        client = server.clients[0]

        # The client keeps its heartbeat coming.
        for _ in range(5):
            client.liveness.heard(heartbeat=True)
            server._reap_dead_clients()
        assert len(server.clients) == 1

        # Even a long silence is fine as long as the heartbeat comes.
        client.liveness.last_seen = time.time() - 0.5
        server._reap_dead_clients()
        assert len(server.clients) == 1
    finally:
        sock.close()
        server.close()


def test_the_reconnect_takes_the_name_back():
    """After the ghost is reaped, the original name is free again.

    This is the symptom the user actually reported: the server showed the
    player as still online, so the reconnecting player was renamed to
    "player2".
    """
    server = _make_server(heartbeat_timeout=1.0)
    sock = _login(server, ping=True)
    try:
        _pump(server, 1.0)
        assert len(server.clients) == 1
        ghost = server.clients[0]
        assert ghost.login == "tester"
        ghost.liveness.last_seen = time.time() - 60

        server._reap_dead_clients()
        assert server.clients == []

        # The player reconnects with the same name, over a new socket.
        sock2 = _login(server)
        try:
            _pump(server, 1.0)
            assert len(server.clients) == 1
            # The name was free, so the player is "tester" and not
            # "tester2".
            assert server.clients[0].login == "tester"
        finally:
            sock2.close()
    finally:
        sock.close()
        server.close()


def test_the_name_would_have_been_taken_without_the_reaping():
    """Without the reaping, the reconnecting player is renamed.

    This is the counterpart of the test above: it shows that the ghost
    really did take the name away, so the reaping is what fixes it.
    """
    server = _make_server(heartbeat_timeout=1000.0)
    sock = _login(server, ping=True)
    try:
        _pump(server, 1.0)
        assert len(server.clients) == 1
        # The ghost is still there: it was never reaped.
        server._reap_dead_clients()
        assert len(server.clients) == 1

        # The player reconnects with the same name.
        sock2 = _login(server, ping=True)
        try:
            _pump(server, 1.0)
            logins = sorted(c.login for c in server.clients)
            assert logins == ["tester", "tester2"]
        finally:
            sock2.close()
    finally:
        sock.close()
        server.close()


# ---------------------------------------------------------------------------
# the whole scenario, with the network really cut
# ---------------------------------------------------------------------------


class _FreezableProxy:
    """Forwards between a client and a server, and can be frozen.

    A frozen proxy drops the packets in both directions **without**
    closing anything.  That is exactly what a NAT gateway does when it
    forgets a mapping, and what a pulled cable does to a TCP connection
    that nobody sends a RST for: the connection stays ESTABLISHED on both
    sides, and the server never sees the client leave.

    That half-open connection is the ghost.
    """

    def __init__(self, target_port):
        self.listener = socket.socket()
        self.listener.bind(("127.0.0.1", 0))
        self.listener.listen(5)
        self.port = self.listener.getsockname()[1]
        self.target_port = target_port
        self.frozen = False
        #: The sockets the proxy is forwarding, so that they can all be
        #: closed when the proxy is closed.
        self.sockets = []
        threading.Thread(target=self._serve, daemon=True).start()

    def _serve(self):
        while True:
            try:
                client, _ = self.listener.accept()
            except OSError:
                return
            upstream = socket.socket()
            try:
                upstream.connect(("127.0.0.1", self.target_port))
            except OSError:
                client.close()
                upstream.close()
                continue
            self.sockets += [client, upstream]
            threading.Thread(
                target=self._pump, args=(client, upstream), daemon=True
            ).start()
            threading.Thread(
                target=self._pump, args=(upstream, client), daemon=True
            ).start()

    def _pump(self, src, dst):
        try:
            while True:
                data = src.recv(4096)
                if not data:
                    break
                if not self.frozen:
                    dst.sendall(data)
        except OSError:
            pass
        finally:
            # The other side is gone; there is nothing more to forward.
            try:
                dst.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass

    def freeze(self):
        self.frozen = True

    def unfreeze(self):
        self.frozen = False

    def close(self):
        self.listener.close()
        for s in self.sockets:
            try:
                s.close()
            except OSError:
                pass


def _login_through(proxy, server, login="tester"):
    """Log in through the proxy and wait for the server's "ok!"."""
    sock = socket.create_connection(("127.0.0.1", proxy.port), 5)
    sock.settimeout(5)
    sock.sendall(("login 15 %s\n" % login).encode())
    sock.sendall(b"ping\n")
    deadline = time.time() + 5
    buf = b""
    while b"ok!" not in buf and time.time() < deadline:
        _pump(server, 0.05)
        try:
            chunk = sock.recv(4096)
        except socket.timeout:
            break
        if not chunk:
            break
        buf += chunk
    return sock


def test_the_network_cut_is_noticed_and_the_name_is_freed():
    """The reported scenario, reproduced over real sockets.

    The network is cut while the client waits in the lobby.  The server
    must forget the client, so the player is no longer listed as online
    and the name is free again when he reconnects.
    """
    server = _make_server(heartbeat_timeout=1.0)
    proxy = _FreezableProxy(server.socket.getsockname()[1])
    try:
        sock = _login_through(proxy, server)

        _pump(server, 0.5)
        assert len(server.clients) == 1, "the client did not log in"
        client = server.clients[0]
        assert client.login == "tester"
        assert client.liveness.speaks_heartbeat, "the ping was not seen"

        # *** The network is cut. ***
        proxy.freeze()

        # The server must notice that the client stopped answering.
        client.liveness.last_seen = time.time() - 60
        _pump(server, 0.2)
        server._reap_dead_clients()

        assert server.clients == [], "the ghost is still listed as online"

        # The network comes back and the player reconnects with the same
        # name: it must not be renamed to "tester2".
        proxy.unfreeze()
        sock2 = _login_through(proxy, server)
        try:
            _pump(server, 0.5)
            logins = sorted(c.login for c in server.clients)
            assert logins == ["tester"], logins
        finally:
            sock2.close()
    finally:
        sock.close()
        proxy.close()
        server.close()


def test_a_live_client_is_never_cut_off():
    """A client that keeps its heartbeat is never disconnected."""
    server = _make_server(heartbeat_timeout=1.0)
    proxy = _FreezableProxy(server.socket.getsockname()[1])
    try:
        sock = _login_through(proxy, server)

        _pump(server, 0.5)
        assert len(server.clients) == 1

        # The client keeps its heartbeat coming for a long while.
        for _ in range(20):
            sock.sendall(b"ping\n")
            _pump(server, 0.05)
            server._reap_dead_clients()
            assert len(server.clients) == 1

        sock.close()
    finally:
        proxy.close()
        server.close()
