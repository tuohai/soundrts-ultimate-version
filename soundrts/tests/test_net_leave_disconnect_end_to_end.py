# -*- coding: utf-8 -*-
"""End-to-end test of the "I am offline but the server shows me online" bug.

The bug reported by the user had three independent causes, all of which
needed a **real socket** to reproduce:

1. the in-game "cancel the game" action sent ``quit``, which the server
   rejected while in the ``Playing`` state, so the room never learned the
   player was leaving;
2. the client never closed the socket, and the server only forgets a client
   once the connection is closed;
3. a client that died without closing its socket was never reaped.

This test drives the **real server** over **real loopback sockets**, which
is the only way to be sure the whole chain (socket -> asynchat -> server
state -> room list) behaves.

The lockstep mechanics are covered by
``test_net_lockstep_end_to_end.py``; this file is only about leaving.
"""

from __future__ import annotations

import logging
import os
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


def _start_a_match(server, pump):
    """Log two clients in and start a match.  Returns (host, guest)."""
    host_addr = server.socket.getsockname()[:2]
    host = _Connection(host_addr[0], host_addr[1], "host", pump)
    guest = _Connection(host_addr[0], host_addr[1], "guest", pump)
    host.do_login()
    guest.do_login()

    host.write_line("create %s 1" % _find_map().name)
    assert _wait_for(
        lambda: (
            _client_of(server, "host") is not None
            and _client_of(server, "host").state.__class__.__name__
            == "OrganizingAGame"
        ),
        pump,
    ), "the host could not create the room"

    game = _client_of(server, "host").game
    assert game is not None
    game.rmg_seed = 1234

    guest.write_line("register %d" % game.id)
    assert _wait_for(
        lambda: (
            _client_of(server, "guest") is not None
            and _client_of(server, "guest").state.__class__.__name__
            == "WaitingForTheGameToStart"
        ),
        pump,
    ), "the guest could not register"

    host.write_line("start")
    assert _wait_for(
        lambda: _client_of(server, "host").state.__class__.__name__ == "Playing",
        pump,
    ), "the game did not start"
    return host, guest


def test_quitting_a_match_removes_the_player_from_the_room(headless_server):
    """The room must not keep listing a player who asked to quit.

    Before the fix the server rejected "quit" in the ``Playing`` state, so
    the player stayed in ``game.players`` and the room kept showing them as
    online.
    """
    server, pump = headless_server
    host, guest = _start_a_match(server, pump)
    try:
        guest_client = _client_of(server, "guest")
        assert guest_client is not None
        game = guest_client.game
        assert game is not None
        assert guest_client in game.players

        # The guest asks to quit, exactly like the in-game "cancel the game".
        guest.write_line("quit")

        assert _wait_for(
            lambda: guest_client not in (game.players or []), pump
        ), "the guest is still listed in the room"

        # The server answered, so the client knows it may go.
        assert _wait_for(
            lambda: any(line == "quit" for line in guest.lines),
            pump,
            connections=(guest,),
        ), "the server did not acknowledge the quit"

        # And the guest is back in the lobby, not in a phantom game.
        assert _wait_for(
            lambda: guest_client.state.__class__.__name__ == "InTheLobby", pump
        ), "the guest did not return to the lobby"
        assert guest_client.game is None
    finally:
        host.close()
        guest.close()


def test_quitting_relays_the_quit_to_the_other_players(headless_server):
    """The other players must learn that someone quit the match.

    The original protocol treated "quit" as a **world order**: it was
    queued in the turn and broadcast to every client, so the remaining
    simulations also dropped the player.  Only relaying it as a raw line
    (which is what the server bookkeeping needs) would leave the other
    clients waiting for a player who is gone.
    """
    server, pump = headless_server
    host, guest = _start_a_match(server, pump)
    try:
        guest_client = _client_of(server, "guest")
        assert guest_client is not None

        # The guest quits.
        guest.write_line("quit")

        # The host (the other player) receives the turn carrying the quit.
        assert _wait_for(
            lambda: any(
                line.startswith("all_orders") and "quit" in line
                for line in host.lines
            ),
            pump,
            connections=(host,),
        ), "the quit was not relayed to the other player"
    finally:
        host.close()
        guest.close()


def test_a_closed_socket_removes_the_player_from_the_room(headless_server):
    """Closing the connection must make the server forget the client.

    The server only drops a client when the connection is closed, so a
    client that leaves without closing its socket stays in the lists.
    """
    server, pump = headless_server
    host, guest = _start_a_match(server, pump)
    try:
        guest_client = _client_of(server, "guest")
        assert guest_client is not None
        game = guest_client.game
        assert game is not None

        # The client goes away without any warning (a crash, a killed
        # process, a network cut).
        guest.sock.close()

        assert _wait_for(
            lambda: _client_of(server, "guest") is None, pump
        ), "the server still knows the disconnected client"
        assert _wait_for(
            lambda: guest_client not in (game.players or []), pump
        ), "the disconnected client is still listed in the room"
    finally:
        host.close()
        try:
            guest.sock.close()
        except OSError:
            pass


def test_a_silent_client_is_reaped_by_the_watchdog(headless_server):
    """A client that stops talking without closing is disconnected.

    This is the case the user hit: the client froze or was killed, so it
    never sent "quit" and never closed the socket.  The server used to keep
    it in ``server.clients`` and in ``game.players`` forever.
    """
    server, pump = headless_server
    host, guest = _start_a_match(server, pump)
    try:
        guest_client = _client_of(server, "guest")
        assert guest_client is not None
        game = guest_client.game
        assert game is not None

        # Pretend the client has been silent for a long time.
        server.silent_client_timeout = 240.0
        guest_client.last_activity = time.time() - 10000

        server._reap_silent_clients()
        pump()

        assert _client_of(server, "guest") is None, (
            "the silent client was not reaped"
        )
        assert guest_client not in (game.players or []), (
            "the silent client is still listed in the room"
        )
    finally:
        host.close()
        try:
            guest.sock.close()
        except OSError:
            pass


def test_a_talking_client_is_never_reaped(headless_server):
    """A client that keeps playing must not be disconnected."""
    server, pump = headless_server
    host, guest = _start_a_match(server, pump)
    try:
        guest_client = _client_of(server, "guest")
        assert guest_client is not None

        server.silent_client_timeout = 240.0
        # The client is talking: the timestamp is fresh.
        guest_client.last_activity = time.time()

        server._reap_silent_clients()
        pump()

        assert _client_of(server, "guest") is not None
        assert guest_client in (guest_client.game.players or [])
    finally:
        host.close()
        guest.close()


def test_a_lobby_idler_that_answers_the_heartbeat_is_not_reaped(headless_server):
    """A client waiting in the lobby answers the heartbeat, so it is safe.

    The lobby used to be deliberately spared by the watchdog, because a
    lobby client sends nothing.  That was what made the ghost possible:
    the client waited in the lobby for half an hour, its connection was
    silently torn down by the NAT, and the server kept listing it as
    online.  Now the lobby client sends a heartbeat, so a lobby client
    that stops answering has a broken connection.
    """
    server, pump = headless_server
    host, guest = _start_a_match(server, pump)
    try:
        # The host is the room admin (OrganizingAGame), the guest plays.
        # Make the host idle in the lobby, but talking: it answers the
        # heartbeat, so the timestamp stays fresh.
        host_client = _client_of(server, "host")
        assert host_client is not None
        host_client.state = _lobby_state()
        host_client.last_activity = time.time()

        server.silent_client_timeout = 240.0
        server._reap_silent_clients()
        pump()

        assert _client_of(server, "host") is not None, (
            "a lobby client that answers the heartbeat was reaped"
        )
    finally:
        host.close()
        guest.close()


def test_a_lobby_idler_that_stops_talking_is_reaped(headless_server):
    """A lobby client whose connection died must be disconnected.

    This is the "别人服务器上依旧显示我在线" half of the report: the
    client's TCP connection died without a FIN (the classic half-open
    connection), so the server never saw a close and kept the player in
    its lists.
    """
    server, pump = headless_server
    host, guest = _start_a_match(server, pump)
    try:
        host_client = _client_of(server, "host")
        assert host_client is not None
        host_client.state = _lobby_state()
        # The connection died silently: the client stopped talking.
        host_client.last_activity = time.time() - 100000

        server.silent_client_timeout = 240.0
        server._reap_silent_clients()
        pump()

        assert _client_of(server, "host") is None, (
            "the ghost is still listed as online"
        )
    finally:
        host.close()
        guest.close()


def _lobby_state():
    from soundrts.serverroom import InTheLobby

    return InTheLobby()


def test_the_room_list_no_longer_shows_the_leaver(headless_server):
    """The room pack sent to other clients must not list the leaver."""
    server, pump = headless_server
    host, guest = _start_a_match(server, pump)
    try:
        guest_client = _client_of(server, "guest")
        game = guest_client.game
        assert game is not None

        guest.write_line("quit")
        assert _wait_for(
            lambda: guest_client not in (game.players or []), pump
        )

        # The room pack (what the server list shows) no longer names the
        # guest.
        packed = game.room_pack()
        assert "guest" not in packed.replace("%2C", ",").split(",")[4]
    finally:
        host.close()
        guest.close()
