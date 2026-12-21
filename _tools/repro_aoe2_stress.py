"""Temporary AoE2 lockstep tests: latency, mismatch, and disconnect behavior."""
from __future__ import annotations

import importlib.util
import logging
import os
import socket
import sys
import threading
import time
import collections

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

from soundrts import config

config.mods = "aoe2"
from soundrts.lib.resource import res

res.set_mods("aoe2")
res.load_rules_and_ai()

from soundrts.batteries import asyncore
from soundrts.servermain import Server
from soundrts.world import World
from soundrts.worldclient import Coordinator, RemoteClient

# Reuse the setup/lockstep helpers from the existing reproduction without
# running its main().
spec = importlib.util.spec_from_file_location("repro_aoe2_online", "_tools/repro_aoe2_online.py")
repro = importlib.util.module_from_spec(spec)
spec.loader.exec_module(repro)
digest = repro.digest
pump_server = repro.pump_server
setup_match = repro.setup_match


class LatencyConn:
    """Wrap a Conn with fixed one-way delays on reads and writes."""

    def __init__(self, conn, read_delay=0.0, write_delay=0.0):
        self.conn = conn
        self.read_delay = read_delay
        self.write_delay = write_delay
        self.read_queue = []
        self._pulled = 0
        self._closed = False

    @property
    def login(self):
        return self.conn.login

    @property
    def sock(self):
        return self.conn.sock

    @property
    def closed(self):
        return self.conn.closed

    def _ready_lines(self):
        now = time.time()
        ready = []
        remaining = []
        for when, line in self.read_queue:
            (ready if when <= now else remaining).append((when, line))
        self.read_queue = remaining
        return [line for _, line in ready]

    def pump(self):
        self.conn.pump()

    def pump_in(self):
        self.conn.pump_in()

    def poll(self):
        self.pump()
        self.pump_in()
        for line in self.conn.lines[-len(self.conn.lines) :]:
            pass
        new = self.conn.lines[self._pulled :]
        self._pulled = len(self.conn.lines)
        for line in new:
            self.read_queue.append((time.time() + self.read_delay, line))
        return self._ready_lines()

    def read_line(self):
        ready = self._ready_lines()
        if ready:
            return ready[0]
        return None

    def write_line(self, line):
        # TCP itself does not reorder; delay only the application write.
        timer = threading.Timer(self.write_delay, self.conn.write_line, args=(line,))
        timer.daemon = True
        timer.start()

    def close(self):
        self.conn.close()


def new_server():
    server = Server(["no_metaserver"], is_standalone=True, host="127.0.0.1", port=0)
    server.login = "reproserver"
    return server


def pump_all(coordinator_list, conns, seconds=0.002):
    pump_server()
    for c in coordinator_list:
        if c.main_server.closed:
            continue
        try:
            c.update()
        except OSError:
            pass
    for c in conns.values():
        if not c.closed:
            c.poll()
    time.sleep(seconds)


def play(server, conns, worlds, coordinators, frames=30, delays=None):
    if delays:
        for login, delay in delays.items():
            original = conns[login]
            conns[login] = LatencyConn(original, read_delay=delay, write_delay=delay)
            for c in coordinators.values():
                if c.login == login:
                    c.main_server = conns[login]
    for _ in range(frames):
        pump_server()
        for coordinator in coordinators.values():
            if coordinator.main_server.read_line() is None:
                continue
            coordinator.update()
        for login, coordinator in coordinators.items():
            pump_server()
            if not coordinator.orders_are_ready():
                continue
            for player, order in coordinator.get_orders():
                coordinator.world.queue_command(player, order)
            coordinator.world.queue_command(None, coordinator.world.update)
        for login, coordinator in coordinators.items():
            # Read the turn that the server just broadcast (the normal client
            # does this in the next interface frame).
            pump_server()
            coordinator.update()
        time.sleep(0.002)
    deadline = time.time() + 10
    while time.time() < deadline:
        times = [w.time for w in worlds.values()]
        if len(set(times)) == 1 and times[0] > 0:
            break
        time.sleep(0.01)


def scenario_latency():
    logging.disable(logging.WARNING)
    server = new_server()
    conns = game = worlds = coordinators = None
    try:
        conns, game, worlds, coordinators, sessions, threads = setup_match(server)
        play(server, conns, worlds, coordinators, frames=30, delays={"guest": 0.05})
        print("[latency] times:", {k: w.time for k, w in worlds.items()})
        print(
            "[latency] full-state digests equal:",
            digest(worlds["host"]) == digest(worlds["guest"]),
        )
    finally:
        teardown(server, conns)


def scenario_version_mismatch():
    logging.disable(logging.WARNING)
    server = new_server()
    conns = game = worlds = coordinators = None
    try:
        conns, game, worlds, coordinators, sessions, threads = setup_match(server)
        # A mismatched rule file changes the login compatibility hash; the
        # server must reject it before a match can be created.
        import soundrts.version as version

        saved = version.CLIENT_COMPATIBILITY
        version.CLIENT_COMPATIBILITY = "99"
        addr = server.socket.getsockname()[:2]
        new_conn = repro.Conn(addr[0], addr[1], "guest", pump_server)
        mismatch = object.__new__(repro.Conn)
        mismatch.__dict__.update(new_conn.__dict__)
        mismatch.login = "mismatch"
        mismatch.write_line("login 99-mismatch-rules-hash mismatch")
        deadline = time.time() + 2
        reply = b""
        while b"\n" not in reply and time.time() < deadline:
            pump_server()
            try:
                reply += mismatch.sock.recv(65536)
            except (BlockingIOError, OSError):
                pass
        print(
            "[version_mismatch] server reply:",
            reply.decode(errors="replace").strip(),
        )
        print(
            "[version_mismatch] game listed for mismatched client:",
            any("cw1 host,guest" in line for line in reply.decode(errors="replace").splitlines()),
        )
        mismatch.close()
        saved = version.CLIENT_COMPATIBILITY
        version.CLIENT_COMPATIBILITY = "99"
        replay = repro.Conn(addr[0], addr[1], "mismatch2", pump_server)
        replay.login_to_server()
        mismatch_reply = "\n".join(replay.lines)
        print(
            "[version_mismatch] game broadcast after login:",
            "game " in mismatch_reply,
        )
        version.CLIENT_COMPATIBILITY = saved
        replay.close()
    finally:
        teardown(server, conns)


def scenario_disconnect_rejoin():
    logging.disable(logging.WARNING)
    server = new_server()
    conns = game = worlds = coordinators = None
    try:
        conns, game, worlds, coordinators, sessions, threads = setup_match(server)
        play(server, conns, worlds, coordinators, frames=10)
        before = digest(worlds["host"])
        conns["guest"].close()
        pump_server()
        pump_all(coordinators.values(), conns)
        print("[disconnect_rejoin] game players after drop:", [c.login for c in game.players])
        print(
            "[disconnect_rejoin] local host has_victory:",
            any(p.has_victory for p in worlds["host"].players),
        )
        print(
            "[disconnect_rejoin] host digest unchanged:",
            digest(worlds["host"]) == before,
        )
        addr = server.socket.getsockname()[:2]
        import soundrts.version as version

        new_conn = repro.Conn(addr[0], addr[1], "guest", pump_server)
        new_conn.login_to_server()
        lobby_lines = []
        deadline = time.time() + 1
        while time.time() < deadline:
            lobby_lines.extend(new_conn.poll())
            time.sleep(0.002)
        print(
            "[disconnect_rejoin] game listed for returning guest:",
            any(str(game.id) in line for line in lobby_lines),
        )
        print(
            "[disconnect_rejoin] returning guest allowed commands:",
            [c for c in server.clients if c.login == "guest"][0].state.__class__.__name__
            if any(c.login == "guest" for c in server.clients)
            else "none",
        )
        new_conn.close()
    finally:
        teardown(server, conns)


def teardown(server, conns):
    if conns:
        for conn in conns.values():
            try:
                conn.close()
            except Exception:
                pass
    for client in list(server.clients):
        try:
            client.close()
        except Exception:
            pass
    try:
        server.close()
    except Exception:
        pass


if __name__ == "__main__":
    log_records = []

    class Capture(logging.Handler):
        def emit(self, record):
            if record.levelno >= logging.WARNING:
                log_records.append(
                    (
                        record.levelname,
                        record.name,
                        record.getMessage(),
                        record.exc_text or "",
                    )
                )

    logging.getLogger().addHandler(Capture())
    scenarios = sys.argv[1:] or ["latency", "version_mismatch", "disconnect_rejoin"]
    for name in scenarios:
        print("\n=== %s ===" % name)
        log_records.clear()
        try:
            globals()["scenario_" + name]()
        except Exception:
            import traceback

            traceback.print_exc()
        counts = collections.Counter(record[0] for record in log_records)
        print("LOG_COUNT", dict(counts))
        for level, logger, message, traceback_text in log_records[:20]:
            print("LOG", level, logger, message[:300])
            if traceback_text:
                print("TRACEBACK", traceback_text[:1000])
