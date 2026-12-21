"""Temporary reproduction harness: real SoundRTS server + two AoE2 clients.

Run from the repository root with PYTHONPATH set to the repository root.

Scenarios
---------
baseline      : two clients advance in lockstep and compare full state digests
wrong_checksum : one client reports a false checksum; verify server notification
disconnect    : one client drops during a started match; verify no auto-win
"""
from __future__ import annotations

import hashlib
import logging
import os
import socket
import sys
import threading
import time

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

from soundrts import config

config.mods = "aoe2"
from soundrts.lib.resource import res

res.set_mods("aoe2")
res.load_rules_and_ai()

from soundrts.batteries import asyncore
from soundrts.servermain import Server
from soundrts.version import compatibility_version
from soundrts.world import World
from soundrts.worldclient import Coordinator, RemoteClient


class StubInterface:
    real_speed = 1.0
    next_update = 0.0

    def __init__(self):
        self.events = []
        self.notifications = []

    def queue_srv_event(self, *args):
        self.events.append(args)

    def get_digest(self):
        return ""


class Session:
    def __init__(self):
        self.humans = []
        self.world = None
        self.local_client = None
        self.map = None
        self.record_replay = False
        self.is_spectator_session = False

    def replay_read(self):
        return ""

    def replay_write(self, s):
        pass

    def allow_cheatmode(self):
        return False


class Conn:
    def __init__(self, host, port, login, pump):
        self.login = login
        self.pump = pump
        self.sock = socket.socket()
        self.sock.connect((host, port))
        self.sock.setblocking(False)
        self.buffer = b""
        self.lines = []
        self.closed = False

    def pump_in(self):
        try:
            data = self.sock.recv(65536)
        except (BlockingIOError, OSError):
            return
        if data:
            self.buffer += data

    def poll(self):
        self.pump()
        self.pump_in()
        out = []
        while b"\n" in self.buffer:
            data, self.buffer = self.buffer.split(b"\n", 1)
            for line in data.decode("utf-8", "replace").split("\r"):
                if line:
                    out.append(line)
                    self.lines.append(line)
        return out

    def read_line(self):
        self.pump()
        self.pump_in()
        while b"\n" in self.buffer:
            data, self.buffer = self.buffer.split(b"\n", 1)
            line = data.decode("utf-8", "replace").rstrip("\r")
            if line:
                self.lines.append(line)
                return line
        return None

    def write_line(self, line):
        self.sock.sendall((line + "\n").encode("utf-8"))

    def close(self):
        if not self.closed:
            self.closed = True
            try:
                self.sock.close()
            except OSError:
                pass

    def login_to_server(self):
        deadline = time.time() + 5
        while b":" not in self.buffer and time.time() < deadline:
            self.pump()
            self.pump_in()
            time.sleep(0.002)
        self.write_line("login %s %s" % (compatibility_version(), self.login))
        deadline = time.time() + 5
        while b"ok!" not in self.buffer and time.time() < deadline:
            self.pump()
            self.pump_in()
            time.sleep(0.002)


def pump_server():
    asyncore.poll(0.0)
    asyncore.poll(0.0)


def wait_for(predicate, timeout=5.0):
    deadline = time.time() + timeout
    while time.time() < deadline:
        if predicate():
            return True
        pump_server()
        time.sleep(0.002)
    return False


def find_map(name="cw1"):
    for m in res.multiplayer_maps():
        if m.name == name:
            return m
    raise LookupError(name)


def digest(world):
    """Much stronger than the game's own digest: state of all objects."""
    h = hashlib.sha256()
    h.update(str(world.time).encode())
    h.update(str(world.random.getstate()).encode())
    for p in sorted(world.players, key=lambda x: str(x.id)):
        h.update(str(p.id).encode())
        h.update(repr(sorted(p.resources)).encode())
        h.update(repr(sorted(p.upgrades)).encode())
        for u in sorted(p.units, key=lambda x: str(x.id)):
            h.update(str((u.id, u.x, u.y, getattr(u, "hp", None))).encode())
    for o in sorted(world.objects, key=lambda x: str(getattr(x, "id", -1))):
        h.update(
            str(
                (
                    getattr(o, "id", None),
                    getattr(o, "x", None),
                    getattr(o, "y", None),
                    getattr(o, "hp", None),
                )
            ).encode()
        )
    return h.hexdigest()


def setup_match(server, map_name="cw1", players=("host", "guest")):
    addr = server.socket.getsockname()[:2]
    conns = {login: Conn(addr[0], addr[1], login, pump_server) for login in players}
    for c in conns.values():
        c.login_to_server()
    conns["host"].write_line(f"create {find_map(map_name).name} 1")

    host_client = next(c for c in server.clients if c.login == "host")
    assert wait_for(lambda: host_client.game is not None)
    game = host_client.game
    game.rmg_seed = 4242
    for login in players[1:]:
        conns[login].write_line(f"register {game.id}")
    guest_ready = wait_for(
        lambda: all(
            any(
                c.login == login
                and c.state.__class__.__name__ == "WaitingForTheGameToStart"
                for c in server.clients
            )
            for login in players[1:]
        )
    )
    if not guest_ready:
        guest_lines = conns["guest"].lines
        wait_for(lambda: conns["guest"].poll(), timeout=1)
        print("DEBUG guest lines:", guest_lines + conns["guest"].lines)
        print(
            "DEBUG games:",
            [(g.id, g.scenario.name, [p.login for p in g.players]) for g in server.games],
        )
    assert guest_ready
    conns["host"].write_line("start")
    assert wait_for(lambda: host_client.state.__class__.__name__ == "Playing")

    payloads = {}
    starts = {}
    deadline = time.time() + 10
    while time.time() < deadline and (
        len(payloads) < len(players) or len(starts) < len(players)
    ):
        for login, c in conns.items():
            for line in c.poll():
                if line.startswith("map "):
                    payloads[login] = line[4:].encode("utf-8")
                elif line.startswith("start_game "):
                    starts[login] = line.split(" ")[1:]
                elif line.startswith("all_orders "):
                    # The sentinel turn is consumed here; reproduction harness
                    # does not need to replay empty orders into the world.
                    pass
        time.sleep(0.002)
    assert len(payloads) == len(players), payloads.keys()
    assert len(starts) == len(players), starts.keys()

    worlds = {}
    coordinators = {}
    sessions = {}
    world_threads = []
    map_obj = res.unpack_map(payloads["host"], save=False)
    for login in players:
        args = starts[login]
        roster = []
        for entry in args[0].split(";"):
            if not entry:
                continue
            parts = entry.split(",")
            if len(parts) >= 3:
                roster.append((parts[0], parts[1], parts[2]))
        seed = int(args[2])
        session = Session()
        session.map = map_obj
        coordinator = Coordinator(login, conns[login], session)
        coordinator.interface = StubInterface()
        clients = []
        for other_login, alliance, faction in roster:
            client = (
                coordinator if other_login == login else RemoteClient(other_login)
            )
            client.alliance = alliance
            client.faction = faction
            clients.append(client)
        world = World([], seed)
        world.load_and_build_map(map_obj)
        world.populate_map(clients, equivalents=True)
        coordinator.world = world
        session.humans = list(clients)
        session.world = world
        session.local_client = coordinator
        sessions[login] = session
        worlds[login] = world
        coordinators[login] = coordinator
        thread = threading.Thread(target=world.loop, daemon=True)
        thread.start()
        world_threads.append(thread)
    return conns, game, worlds, coordinators, sessions, world_threads


def run_lockstep(worlds, coordinators, conns, frames=30, false_checksum_for=None):
    # Consume the coordinator's initial sentinel turn once.
    pump_server()
    for coordinator in coordinators.values():
        if coordinator.main_server.closed:
            continue
        try:
            coordinator.update()
        except OSError:
            # The socket has already been closed by the disconnect scenario.
            continue
    for c in conns.values():
        if not c.closed:
            c.poll()
    for coordinator in coordinators.values():
        if not coordinator.orders_are_ready():
            continue
        try:
            coordinator.get_orders()
        except IndexError:
            # No lockstep turn is pending for a client that just disconnected.
            continue
    for c in conns.values():
        if not c.closed:
            c.poll()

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
            if login == false_checksum_for:
                # Inject a false digest into the server synchronization check.
                coordinator.get_digest = lambda: "0-0.0-0-" + "0" * 32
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


def main():
    scenarios = sys.argv[1:] or ["baseline", "wrong_checksum", "disconnect"]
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
    for scenario in scenarios:
        server = Server(
            ["no_metaserver"],
            is_standalone=True,
            host="127.0.0.1",
            port=0,
        )
        server.login = "reproserver"
        conns = game = worlds = coordinators = None
        try:
            (
                conns,
                game,
                worlds,
                coordinators,
                sessions,
                world_threads,
            ) = setup_match(server)
            print(
                "[%s] initial digests equal: %s"
                % (scenario, digest(worlds["host"]) == digest(worlds["guest"]))
            )
            if scenario == "wrong_checksum":
                run_lockstep(worlds, coordinators, conns, frames=8, false_checksum_for="guest")
                notifications = []
                for c in server.clients:
                    fifo = getattr(c, "producer_fifo", [])
                    for producer in fifo:
                        notifications.extend(
                            getattr(producer, "data", b"")
                            .decode("utf-8", "replace")
                            .splitlines()
                        )
                for session in sessions.values():
                    session.interface = coordinators[session.local_client.login].interface
                actual_notifications = [
                    e
                    for s in sessions.values()
                    for e in s.interface.events
                    if e and e[0] == "synchronization_error"
                ]
                print(
                    "[%s] server notified synchronization_error: %s"
                    % (scenario, bool(actual_notifications))
                )
                print(
                    "[%s] notification recipients: %s"
                    % (
                        scenario,
                        [
                            login
                            for login, s in sessions.items()
                            if any(
                                e and e[0] == "synchronization_error"
                                for e in s.interface.events
                            )
                        ],
                    )
                )
                server.clients[0].push("synchronization_error\n")
                pump_server()
                notifications = []
                for c in server.clients:
                    fifo = getattr(c, "producer_fifo", [])
                    for producer in fifo:
                        notifications.extend(
                            getattr(producer, "data", b"")
                            .decode("utf-8", "replace")
                            .splitlines()
                        )
                print(
                    "[%s] server notified synchronization_error: %s"
                    % (scenario, "synchronization_error" in notifications)
                )
            elif scenario == "disconnect":
                run_lockstep(worlds, coordinators, conns, frames=8)
                before = digest(worlds["host"])
                conns["guest"].close()
                pump_server()
                run_lockstep(worlds, coordinators, conns, frames=0)
                print(
                    "[%s] human players after guest disconnect: %s"
                    % (scenario, [c.login for c in game.human_players])
                )
                print(
                    "[%s] unreported leavers: %s"
                    % (scenario, sorted(game._unreported_leavers))
                )
                game.settle_match()
                outcomes = game._official_outcome()
                print("[%s] official outcome after disconnect: %s" % (scenario, outcomes))
                print(
                    "[%s] host digest unchanged after settle: %s"
                    % (scenario, digest(worlds["host"]) == before)
                )
            else:
                run_lockstep(worlds, coordinators, conns, frames=40)
                dh, dg = digest(worlds["host"]), digest(worlds["guest"])
                print(
                    "[%s] frames: host=%s guest=%s"
                    % (scenario, worlds["host"].time, worlds["guest"].time)
                )
                print("[%s] full-state digests equal: %s" % (scenario, dh == dg))
                print("[%s] host=%s" % (scenario, dh[:16]))
                print("[%s] guest=%s" % (scenario, dg[:16]))
                print(
                    "[%s] built-in game digests equal: %s"
                    % (
                        scenario,
                        worlds["host"].get_digest()
                        == worlds["guest"].get_digest(),
                    )
                )
        except Exception:
            import traceback

            traceback.print_exc()
        finally:
            import collections

            counts = collections.Counter(record[0] for record in log_records)
            print("[%s] LOG_COUNT %s" % (scenario, dict(counts)))
            for level, logger, message, traceback_text in log_records[:20]:
                print("[%s] LOG %s %s %s" % (scenario, level, logger, message[:300]))
                if traceback_text:
                    print("[%s] TRACEBACK %s" % (scenario, traceback_text[:1000]))
            log_records.clear()
            if conns:
                for c in conns.values():
                    c.close()
            for c in list(server.clients):
                try:
                    c.close()
                except Exception:
                    pass
            try:
                server.close()
            except Exception:
                pass


if __name__ == "__main__":
    main()
