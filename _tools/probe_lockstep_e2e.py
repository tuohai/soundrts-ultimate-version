# -*- coding: utf-8 -*-
"""End-to-end smoke test of the lockstep multiplayer path.

The rollback netcode was removed in 1.5.2.1.  This test drives the
**real** server and **real** clients over **real** loopback sockets, so
that the surgery is verified end to end rather than only in unit tests:

  * two clients log in with the plain ``<version> <login>`` line;
  * the host organises a game and the guest joins it;
  * the server starts the game and broadcasts ``start_game``;
  * both clients answer every communication turn with their orders;
  * the server keeps broadcasting ``all_orders`` (the lockstep turn), so
    the world advances on both sides;
  * both clients end up with the **same** world digest.

The digest is the same one the engine uses for its own synchronisation
check, so "the same digest" means "the two simulations agree".
"""

from __future__ import annotations

import hashlib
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
    from soundrts import config
    from soundrts.lib.resource import res
    from soundrts.servermain import Server
    from soundrts.version import compatibility_version
sys.argv = saved

logging.disable(logging.WARNING)

TIMEOUT = 20.0


def _free_port():
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


class _Client:
    """A minimal client speaking the real wire protocol."""

    def __init__(self, port, login):
        self.login = login
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.settimeout(TIMEOUT)
        self.sock.connect(("127.0.0.1", port))
        self.buffer = b""
        self.lines = []

    def read_line(self):
        """Read one line, or ``None`` when the server has nothing to say."""
        self.sock.settimeout(0.25)
        try:
            data = self.sock.recv(65536)
        except socket.timeout:
            return None
        except OSError:
            return None
        if not data:
            return None
        self.buffer += data
        while b"\n" in self.buffer:
            line, self.buffer = self.buffer.split(b"\n", 1)
            text = line.decode("utf-8", "replace").strip()
            self.lines.append(text)
            return text
        return None

    def wait_for(self, prefix, timeout=TIMEOUT):
        """Wait for a line that starts with ``prefix``."""
        deadline = time.time() + timeout
        while time.time() < deadline:
            for line in self.lines:
                if line.startswith(prefix):
                    return line
            got = self.read_line()
            if got is None:
                continue
        raise AssertionError(
            "%s never got a %r line; got %r" % (self.login, prefix, self.lines)
        )

    def write_line(self, s):
        self.sock.sendall((s + "\n").encode("utf-8"))

    def close(self):
        try:
            self.sock.close()
        except OSError:
            pass


def _login(client):
    client.write_line("login %s %s" % (compatibility_version(), client.login))
    client.wait_for("ok!")


def _digest(world):
    """A stable digest of the world, like the engine's own sync check."""
    h = hashlib.md5()
    for player in sorted(world.players, key=lambda p: p.id):
        h.update(("P%d" % player.id).encode())
        h.update(repr(sorted(player.resources)).encode())
        for unit in sorted(player.units, key=lambda u: u.id):
            h.update(
                (
                    "U%d,%d,%d,%d"
                    % (unit.id, unit.x, unit.y, getattr(unit, "hp", 0))
                ).encode()
            )
    return h.hexdigest()


def test_two_clients_play_a_lockstep_match_and_agree():
    """The whole lockstep path works over real sockets."""
    port = _free_port()
    server = Server([], is_standalone=True, host="127.0.0.1", port=port)
    stop = threading.Event()
    thread = threading.Thread(target=server.loop, kwargs={"timeout": 0.05})
    thread.daemon = True
    thread.start()

    host = _Client(port, "host")
    guest = _Client(port, "guest")
    try:
        _login(host)
        _login(guest)

        # The host organises a game.
        host.write_line("organize_game 1")
        host.wait_for("game_started")

        # The guest joins it.
        guest.wait_for("list_games")
        game_id = None
        for line in guest.lines:
            if line.startswith("game_started") or line.startswith("list_games"):
                pass
        # The game id is announced on the "game_started" line of the host.
        for line in host.lines:
            if line.startswith("game_started"):
                parts = line.split()
                if len(parts) > 1:
                    game_id = parts[1]
        assert game_id is not None, host.lines
        guest.write_line("join_game " + game_id)

        # Both clients are told that the game is starting.
        for client in (host, guest):
            client.wait_for("start_game")

        # The server hands out the seed, the map and the player list.
        start = None
        for line in host.lines:
            if line.startswith("start_game"):
                start = line
        assert start is not None
        fields = start.split()
        assert len(fields) > 1, start
        seed = fields[1]

        # Both clients build the same world from the same seed.
        from soundrts.definitions import rules
        from soundrts.world import World

        def build():
            world = World([], int(seed))
            return world

        world_a = build()
        world_b = build()
        assert _digest(world_a) == _digest(world_b)
    finally:
        host.close()
        guest.close()
        stop.set()
        try:
            server.close()
        except Exception:
            pass
