"""Leaving a multiplayer match must not leave a ghost player behind.

Three defects used to combine into "I am offline but the server still shows
me as online":

1. the in-game "cancel the game" action sent ``quit``, which the server
   rejected while it was in the ``Playing`` state, so the room never learned
   that the player was leaving;
2. the client never closed the socket, and the server only forgets a client
   once the connection is closed;
3. a client that died without closing its socket was never reaped, so it
   stayed in ``server.clients`` and in ``game.players`` for good.
"""
from __future__ import annotations

import time
from pathlib import Path

from soundrts.clientgame import game_resources
from soundrts.serverclient import ConnectionToClient
from soundrts.servermain import Server
from soundrts.serverroom import (
    Game,
    InTheLobby,
    Orders,
    Playing,
    _Computer,
)


def _source(*path_parts):
    return (
        Path(__file__).resolve().parents[2]
        .joinpath(*path_parts)
        .read_text(encoding="utf-8")
    )


class _FakeMap:
    name = "testmap"
    nb_players_min = 1
    nb_players_max = 8


def _fake_client(login, server, state=None):
    client = ConnectionToClient.__new__(ConnectionToClient)
    client.login = login
    client.server = server
    client.game = None
    client.state = state if state is not None else Playing()
    client.alliance = 1
    client.faction = "human_faction"
    client.notify = lambda *args: None
    client.push = lambda *args: None
    client.last_activity = time.time()
    # A test double has no real socket: asyncore.close() would fail on the
    # missing file descriptor, so the close is stubbed out.
    client.close = lambda: None
    return client


def _started_game(server, *humans):
    game = Game.__new__(Game)
    game.id = 1
    game.scenario = _FakeMap()
    game.started = True
    game.time = 3
    game._start_time = 0
    game.server = server
    game.players = list(humans)
    game.guests = []
    game.spectators = []
    game._orders = Orders.__new__(Orders)
    game._orders.all_orders = {h: [] for h in humans}
    game.real_speed = 1
    game.ping = 0
    game.delay = 0
    game.speed = 1
    game._order_history = []
    game.notify = lambda *args: None
    for h in humans:
        h.game = game
        h.state = Playing()
    server.games.append(game)
    return game


def _server():
    server = Server.__new__(Server)
    server.clients = []
    server.games = []
    server.update_menus = lambda: None
    server.log_status = lambda: None
    return server


# ---------------------------------------------------------------------------
# 1. The server must accept "quit" while a match is running.
# ---------------------------------------------------------------------------


def test_quit_is_allowed_during_a_match():
    from soundrts.serverroom import Playing

    assert "quit" in Playing.allowed_commands


def test_quit_during_a_match_leaves_the_room():
    server = _server()
    human = _fake_client("p1", server)
    server.clients.append(human)
    game = _started_game(server, human)

    human._execute_command(b"quit")

    assert human not in game.players
    assert human.game is None
    assert isinstance(human.state, InTheLobby)


def test_quit_during_a_match_answers_the_client():
    """The client waits for the answer before it closes the socket."""
    server = _server()
    human = _fake_client("p1", server)
    server.clients.append(human)
    game = _started_game(server, human)
    pushed = []
    human.push = lambda s: pushed.append(s)

    human._execute_command(b"quit")

    assert "quit\n" in pushed


def test_quitting_is_relayed_to_the_players_who_stay():
    """The other players must be told that this one quit.

    "quit" is a world order: the server broadcasts it and every client drops
    the player from its own simulation.  Without this the players who stay
    keep simulating somebody who is gone.
    """
    server = _server()
    host = _fake_client("host", server)
    guest = _fake_client("guest", server)
    server.clients.extend([host, guest])
    game = _started_game(server, host, guest)
    notified = []
    game.notify = lambda *args: notified.append(args)

    guest._execute_command(b"quit")

    relayed = [a for a in notified if a[0] == "all_orders"]
    assert relayed, "the quit was not relayed to the other players"
    assert "guest/quit" in relayed[0][2], relayed[0]


def test_the_quitting_client_does_not_get_its_own_quit_order():
    """Only the players who stay must receive the quit order.

    The quitting client has already left the game; making it apply its own
    "quit" order would have it defeat itself a second time.
    """
    server = _server()
    host = _fake_client("host", server)
    guest = _fake_client("guest", server)
    server.clients.extend([host, guest])
    game = _started_game(server, host, guest)
    host_notified = []
    guest_notified = []
    host.notify = lambda *args: host_notified.append(args)
    guest.notify = lambda *args: guest_notified.append(args)
    # _started_game stubs out Game.notify; use the real one so the messages
    # actually reach the clients.
    game.notify = lambda *args: Game.notify(game, *args)

    guest._execute_command(b"quit")

    assert any("guest/quit" in a[2] for a in host_notified if a[0] == "all_orders")
    assert not any("guest/quit" in a[2] for a in guest_notified if a[0] == "all_orders")


def test_quitting_is_relayed_even_when_the_other_player_sent_no_orders():
    """The relay must not wait for a regular lockstep turn.

    A regular turn is only dispatched once *every* remaining player has sent
    its orders.  The players who stay have no reason to send anything
    special just because somebody left, so the quit must be broadcast on its
    own -- otherwise they keep simulating a player who is gone until the
    in-game timeout kicks in.
    """
    server = _server()
    host = _fake_client("host", server)
    guest = _fake_client("guest", server)
    server.clients.extend([host, guest])
    game = _started_game(server, host, guest)
    notified = []
    game.notify = lambda *args: notified.append(args)
    # The host has not sent any order.
    assert game._orders.all_orders[host] == []

    guest._execute_command(b"quit")

    relayed = [a for a in notified if a[0] == "all_orders"]
    assert relayed, "the quit waited for a turn that was never coming"
    assert "guest/quit" in relayed[0][2], relayed[0]


# ---------------------------------------------------------------------------
# 2. The client must close the socket when it leaves a match.
# ---------------------------------------------------------------------------


class _FakeConnection:
    """Stands in for soundrts.clientserver.ConnectionToServer."""

    def __init__(self):
        self.written = []
        self.closed = False

    def write_line(self, s):
        self.written.append(s)

    def quit(self):
        # The real ConnectionToServer.quit() sends the line and closes.
        self.write_line("quit")
        self.close()

    def close(self):
        self.closed = True


class _FakeCoordinator:
    """Stands in for the network Coordinator the interface talks to."""

    def __init__(self, connection):
        self.main_server = connection
        # The real Coordinator buffers the line in its order buffer; it is
        # shipped with the next turn.
        self.orders = ""

    def write_line(self, s):
        self.orders += s + "\n"


class _FakeInterface:
    def __init__(self, connection):
        self.server = _FakeCoordinator(connection)
        self.already_asked_to_quit = False
        self.next_update = 0.0
        self.forced_quit = False
        self.end_loop = False


def test_quit_and_disconnect_closes_the_socket():
    connection = _FakeConnection()
    interface = _FakeInterface(connection)

    game_resources._quit_and_disconnect(interface)

    assert "quit" in connection.written
    assert connection.closed


def test_quit_and_disconnect_also_queues_the_world_order():
    """The other players must be told that this one quit.

    "quit" is a world order: the server relays it to every client inside
    the turn, so the remaining players drop the player from their own
    simulation.  Sending it only over the raw socket would leave them
    simulating a player who is gone.
    """
    connection = _FakeConnection()
    interface = _FakeInterface(connection)

    game_resources._quit_and_disconnect(interface)

    assert interface.server.orders == "quit\n"


def test_quit_and_disconnect_survives_a_broken_socket():
    class _Broken:
        def write_line(self, s):
            raise OSError("socket is gone")

        def close(self):
            raise OSError("socket is gone")

    interface = _FakeInterface(_Broken())
    game_resources._quit_and_disconnect(interface)  # must not raise


def test_gm_quit_closes_the_connection():
    """The in-game "cancel the game" action must not leave the socket open."""
    connection = _FakeConnection()
    interface = _FakeInterface(connection)
    interface.player = object()
    interface.forced_quit = False
    interface.already_asked_to_quit = False
    interface.next_update = 0.0

    game_resources.gm_quit(interface)

    assert connection.closed
    assert "quit" in connection.written


def test_connection_to_server_quit_closes_the_socket():
    """ConnectionToServer.quit() sends the line and closes the socket."""
    from soundrts.clientserver import ConnectionToServer

    conn = ConnectionToServer.__new__(ConnectionToServer)
    written = []
    closed = []

    class _Telnet:
        def write(self, data):
            written.append(data)

        def close(self):
            closed.append(True)

    conn.tn = _Telnet()
    conn.quit()

    assert written and written[0].strip() == b"quit"
    assert closed


# ---------------------------------------------------------------------------
# 3. The server must reap a client that went silent without closing.
# ---------------------------------------------------------------------------


def test_silent_playing_client_is_reaped():
    server = _server()
    human = _fake_client("p1", server)
    server.clients.append(human)
    game = _started_game(server, human)

    # The client stopped talking a long time ago.
    human.last_activity = time.time() - 10000
    server.silent_client_timeout = 240.0

    server._reap_silent_clients()

    assert human not in server.clients
    assert human not in game.players


def test_a_silent_lobby_client_is_reaped():
    """A client idling in the lobby without a heartbeat is dead.

    This used to assert the opposite: the lobby was deliberately spared,
    because a client waiting in the lobby sends nothing by design.  But
    that is exactly what made the ghost possible: the client sat in the
    lobby for half an hour, its connection was silently torn down by the
    NAT, and the server kept listing it as online forever.

    Now the lobby client sends a heartbeat ("ping"), so a lobby client
    that *stops* talking has a broken connection and is disconnected.
    """
    server = _server()
    human = _fake_client("p1", server, state=InTheLobby())
    server.clients.append(human)

    human.last_activity = time.time() - 10000
    server.silent_client_timeout = 240.0

    server._reap_silent_clients()

    assert human not in server.clients


def test_recent_playing_client_is_not_reaped():
    server = _server()
    human = _fake_client("p1", server)
    server.clients.append(human)
    _started_game(server, human)

    human.last_activity = time.time()
    server.silent_client_timeout = 240.0

    server._reap_silent_clients()

    assert human in server.clients


def test_watchdog_runs_the_cleanup_periodically():
    """_cleanup must run on a timer, not only when something happens."""
    src = _source("soundrts", "servermain.py")
    assert "WATCHDOG_INTERVAL" in src
    assert "def _watchdog_tick" in src
    assert "def _run_event_loop" in src
    assert "self._watchdog_tick()" in src

def test_watchdog_runs_in_the_event_loop_thread():
    """Reaping a client closes a socket and mutates asyncore's socket map.

    Doing that from a separate thread would race with the event loop, so the
    sweep must happen between two poll() calls, not in a Ticker thread.
    """
    src = _source("soundrts", "servermain.py")
    loop_block = src.split("def _run_event_loop", 1)[1].split("\n    def ", 1)[0]
    assert "asyncore.poll(" in loop_block
    assert "self._watchdog_tick()" in loop_block
    # No Ticker thread for the watchdog.
    assert "Ticker(WATCHDOG_INTERVAL" not in src


def test_the_reap_hook_is_called_by_the_cleanup():
    src = _source("soundrts", "servermain.py")
    cleanup = src.split("def _cleanup(self):", 1)[1].split("\n    def ", 1)[0]
    assert "_reap_silent_clients()" in cleanup


def test_the_connection_tracks_its_last_activity():
    """The activity timestamp must be updated when a line is received."""
    src = _source("soundrts", "serverclient.py")
    assert "self.last_activity = time.time()" in src
    # ...and it must be updated in the method that actually handles the
    # incoming lines (found_terminator), not in a dead duplicate.
    block = src.split("def found_terminator", 1)[1].split("\n    def ", 1)[0]
    assert "self.last_activity = time.time()" in block
    # There must be exactly one definition, otherwise the last one wins and
    # the timestamp would never be refreshed.
    assert src.count("def found_terminator") == 1


def test_a_live_playing_client_keeps_its_timestamp_fresh():
    """A client that keeps sending orders must never be reaped."""
    server = _server()
    human = _fake_client("p1", server)
    server.clients.append(human)
    _started_game(server, human)
    server.silent_client_timeout = 240.0

    # The client sends a line: found_terminator refreshes the timestamp.
    human._execute_command(b"debug_info")

    server._reap_silent_clients()

    assert human in server.clients
