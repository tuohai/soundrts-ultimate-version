# -*- coding: utf-8 -*-
"""The server decides the official result of a multiplayer match.

The server does not simulate the match: it decides from the end-of-match
reports it receives over the real protocol, and it records the result in
the player records.  This test speaks the protocol to a real server on an
ephemeral loopback port:

* the host creates a room, the guest registers, the host starts it;
* both clients send ``match_result`` (agreeing: one win, one loss);
* both clients send ``quit_game``;
* the server records exactly one win for the winner, one loss for the
  loser, and sends both of them the official result.

A second test makes the reports disagree (two winners): nobody is then
credited a win.
"""

from __future__ import annotations

import os
import socket
import time
import warnings

import pytest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    from soundrts.batteries import asyncore
    from soundrts.lib.resource import res
    from soundrts.servermain import Server
    from soundrts.version import compatibility_version


class _Connection:
    """A raw client connection speaking the server's line protocol."""

    def __init__(self, host, port, login, pump):
        self.login = login
        self.pump = pump
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.settimeout(5.0)
        self.sock.connect((host, port))
        self.sock.setblocking(False)
        self.buffer = b""

    def write_line(self, line):
        self.sock.sendall((line + "\n").encode("utf-8"))

    def _pump_in(self):
        try:
            data = self.sock.recv(65536)
        except (BlockingIOError, OSError):
            return
        if data:
            self.buffer += data

    def read_until(self, marker, timeout=5.0):
        deadline = time.time() + timeout
        while time.time() < deadline:
            self.pump()
            self._pump_in()
            if marker in self.buffer:
                index = self.buffer.find(marker)
                head = self.buffer[: index + len(marker)]
                self.buffer = self.buffer[index + len(marker):]
                return head
            time.sleep(0.001)
        return None

    def read_line(self, timeout=5.0):
        deadline = time.time() + timeout
        while time.time() < deadline:
            self.pump()
            self._pump_in()
            if b"\n" in self.buffer:
                line, self.buffer = self.buffer.split(b"\n", 1)
                return line.decode("utf-8", "replace").rstrip("\r")
            time.sleep(0.001)
        return None

    def login_to_server(self):
        # The server greets with ":" (no newline), then answers "ok!".
        assert self.read_until(b":") == b":"
        self.write_line("login %s %s" % (compatibility_version(), self.login))
        assert self.read_until(b"ok!") is not None

    def close(self):
        try:
            self.sock.close()
        except OSError:
            pass


def _find_map(name="jl1"):
    for candidate in res.multiplayer_maps():
        if candidate.name == name:
            return candidate
    for candidate in res.multiplayer_maps():
        if name in candidate.name:
            return candidate
    raise LookupError("no multiplayer map named %r" % name)


@pytest.fixture
def headless_server(tmp_path, monkeypatch):
    """A real server on an ephemeral loopback port, records in tmp_path."""
    from soundrts import player_records

    server = Server(["no_metaserver"], is_standalone=True, host="127.0.0.1", port=0)
    server.login = "testserver"
    server.player_records = player_records.PlayerRecords(str(tmp_path))
    monkeypatch.setattr(player_records, "CONFIG_DIR_PATH", str(tmp_path))

    def pump():
        asyncore.poll(0.0)
        asyncore.poll(0.0)

    try:
        yield server, pump
    finally:
        for client in list(server.clients):
            try:
                client.close()
            except Exception:
                pass
        try:
            server.close()
        except Exception:
            pass


def _start_match(server, pump):
    """Host + guest, a started room; returns the two connections and room."""
    host_addr = server.socket.getsockname()[:2]
    host = _Connection(host_addr[0], host_addr[1], "host", pump)
    guest = _Connection(host_addr[0], host_addr[1], "guest", pump)
    host.login_to_server()
    guest.login_to_server()
    host.write_line("create %s 1" % _find_map().name)

    def wait_for(predicate, timeout=5.0):
        deadline = time.time() + timeout
        while time.time() < deadline:
            if predicate():
                return True
            pump()
            time.sleep(0.001)
        return False

    def client_of(login):
        for client in server.clients:
            if client.login == login:
                return client
        return None

    assert wait_for(lambda: client_of("host") and client_of("host").game is not None)
    game = client_of("host").game
    guest.write_line("register %d" % game.id)
    assert wait_for(
        lambda: client_of("guest") and client_of("guest").state.__class__.__name__
        == "WaitingForTheGameToStart"
    )
    host.write_line("start")
    assert wait_for(lambda: client_of("host") and client_of("host").state.__class__.__name__ == "Playing")
    return host, guest, game


def _read_until(connection, prefix, timeout=5.0):
    deadline = time.time() + timeout
    seen = []
    while time.time() < deadline:
        line = connection.read_line(timeout=deadline - time.time())
        if line is None:
            break
        seen.append(line)
        if line.startswith(prefix):
            return line, seen
    return None, seen


def test_agreeing_reports_are_recorded_by_the_server(headless_server):
    server, pump = headless_server
    host, guest, game = _start_match(server, pump)
    try:
        host.write_line("match_result win 640")
        guest.write_line("match_result loss 100")
        host.write_line("quit_game")
        guest.write_line("quit_game")

        host_result, _ = _read_until(host, "official_result ")
        guest_result, _ = _read_until(guest, "official_result ")
        assert host_result == "official_result win 1"
        assert guest_result == "official_result loss 1"

        records = server.player_records
        assert records.get("host")["wins"] == 1
        assert records.get("guest")["losses"] == 1
        assert not game.human_players
    finally:
        host.close()
        guest.close()


def test_disagreeing_reports_credit_no_win(headless_server):
    server, pump = headless_server
    host, guest, game = _start_match(server, pump)
    try:
        host.write_line("match_result win 500")
        guest.write_line("match_result win 500")
        host.write_line("quit_game")
        guest.write_line("quit_game")

        host_result, _ = _read_until(host, "official_result ")
        assert host_result == "official_result draw 0"
        assert server.player_records.get("host")["wins"] == 0
        assert server.player_records.get("guest")["wins"] == 0
    finally:
        host.close()
        guest.close()
