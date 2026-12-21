# -*- coding: utf-8 -*-
"""Headless 5-client lockstep soak test against the jitian server.

Every player is represented by the real multiplayer ``Coordinator`` client:
its scripted orders are sent to the remote server, the server broadcasts the
lockstep ``all_orders`` turn, and only then does each local world apply them.
This is the same command path a human client uses in a real multiplayer game.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import logging
import os
import sys
import threading
import time
import warnings
from pathlib import Path

ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

_saved_argv = sys.argv
sys.argv = [sys.executable]
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    from soundrts.batteries import asyncore  # noqa: F401
    from soundrts import config
    from soundrts.clientserver import ConnectionToServer
    from soundrts.lib import chronometer as chrono
    from soundrts.lib.group import encode as encode_group
    from soundrts.lib.resource import res
    from soundrts.world import World
    from soundrts.worldclient import Coordinator, RemoteClient
sys.argv = _saved_argv

logging.disable(logging.WARNING)

HOST = "49.235.166.102"
PORT = 2500
LOGINS = ["soak5a", "soak5b", "soak5c", "soak5d", "soak5e"]
DEFAULT_SECONDS = 40 * 60


def log(message: str) -> None:
    stamp = time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime())
    line = f"{stamp} {message}\n"
    print(line, end="", flush=True)
    with open(LOG_PATH, "a", encoding="utf-8") as handle:
        handle.write(line)


class StubInterface:
    real_speed = 1.0
    next_update = 0.0

    def __init__(self):
        self.events = []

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


def wait_for_line(connection, prefix, timeout=10.0):
    deadline = time.time() + timeout
    kept = []
    try:
        while time.time() < deadline:
            line = connection.read_line()
            if line is None:
                time.sleep(0.01)
                continue
            if line.startswith(prefix):
                connection._pending_lines[0:0] = kept
                return line
            kept.append(line)
    finally:
        connection._pending_lines[0:0] = kept
    raise TimeoutError(f"timed out waiting for {prefix!r}")


def digest_world(world):
    h = hashlib.md5()
    for player in sorted(world.players, key=lambda p: str(p.id)):
        h.update(f"P{player.id}".encode())
        h.update(repr(sorted(player.resources)).encode())
        for unit in sorted(player.units, key=lambda u: str(u.id)):
            h.update(f"U{unit.id},{unit.x},{unit.y}".encode())
    return h.hexdigest()


def send_heartbeats(connections):
    for connection in connections:
        connection.maybe_ping()
        connection.check_pong()


def scripted_orders(coordinator, world):
    """Issue economy orders through the real Coordinator command path."""
    player = coordinator.player
    if player is None:
        return 0
    issued = 0
    townhalls = [
        u
        for u in player.units
        if u.__class__.__name__.lower() in ("townhall", "town_center")
    ]
    workers = [u for u in player.units if hasattr(u, "gather")]
    if townhalls and len(workers) < 12:
        coordinator.write_line(f"control {encode_group([u.id for u in townhalls])}")
        coordinator.write_line("order 1 0 train peasant")
        issued += 2
    for worker in workers[:4]:
        if getattr(worker, "order", None):
            continue
        targets = sorted(
            (
                o
                for o in world.active_objects
                if getattr(o, "is_resource", False) and o.place is not None
            ),
            key=lambda o: abs(o.x - worker.x) + abs(o.y - worker.y),
        )
        if targets:
            coordinator.write_line(f"control {worker.id}")
            coordinator.write_line(f"order 0 0 default {targets[0].id}")
            issued += 2
    return issued


def pump_coordinator(coordinator):
    """Feed every received server line through the real Coordinator.update()."""
    lines = []
    while True:
        line = coordinator.main_server.read_line()
        if line is None:
            break
        lines.append(line)
    if lines:
        coordinator.main_server._pending_lines.extend(lines)
    sync_errors = 0
    all_orders = 0
    for line in lines:
        if line.startswith("synchronization_error"):
            sync_errors += 1
        elif line.startswith("all_orders "):
            all_orders += 1
    for _ in lines:
        coordinator.update()
    return sync_errors, all_orders


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seconds", type=int, default=DEFAULT_SECONDS)
    parser.add_argument("--label", default="jitian-5p-aoe2-m2-40min")
    args = parser.parse_args()

    global LOG_PATH
    run_id = time.strftime("%Y%m%d-%H%M%S")
    report_path = ROOT / f"soak_jitian_{run_id}.json"
    LOG_PATH = ROOT / f"soak_jitian_{run_id}.log"

    config.mods = "aoe2"
    res.set_mods("aoe2")

    connections = []
    try:
        log(
            f"START label={args.label} host={HOST}:{PORT} "
            f"clients={len(LOGINS)} duration={args.seconds}s"
        )
        for login in LOGINS:
            config.login = login
            connection = ConnectionToServer(HOST, PORT)
            welcome = wait_for_line(connection, "welcome ")
            log(f"LOGIN {login}: {welcome}")
            connections.append(connection)

        host = connections[0]
        host.write_line("create m2 1")
        wait_for_line(host, "game_admin_menu")
        host.write_line(f"invite {LOGINS[1]}")
        guest = connections[1]
        invitation_line = None
        deadline = time.time() + 10.0
        while time.time() < deadline:
            line = guest.read_line()
            if line and line.startswith("invitations ") and line != "invitations ":
                invitation_line = line
                break
            if line == "":
                guest.maybe_ping(force=True)
            send_heartbeats(connections)
            time.sleep(0.02)
        if not invitation_line:
            raise TimeoutError("no invitation with room id")
        game_id = invitation_line.split()[1].split(",")[0]
        log(f"ROOM id={game_id} map=m2 mod=aoe2")

        map_lines = {}
        for connection in connections[1:]:
            connection.write_line(f"register {game_id}")
        deadline = time.time() + 15.0
        for connection in connections[1:]:
            while time.time() < deadline:
                data = connection.tn.read_very_eager().decode("utf-8", "replace")
                lines = data.splitlines()
                if any(line.startswith("game_guest_menu") for line in lines):
                    map_line = next(
                        (line for line in lines if line.startswith("map ")), None
                    )
                    if map_line:
                        map_lines[connection] = map_line[4:].encode("utf-8")
                        break
                send_heartbeats(connections)
                time.sleep(0.02)
            else:
                raise TimeoutError("guest did not receive game_guest_menu and map")
        log("ROOM all five clients registered and received maps")

        host.write_line("start")
        map_lines[connections[0]] = wait_for_line(host, "map ")[4:].encode("utf-8")
        for connection in connections:
            while connection.read_line() is not None:
                pass
        starts = {}
        deadline = time.time() + 20.0
        while time.time() < deadline and len(starts) < len(LOGINS):
            for connection in connections:
                line = connection.read_line()
                if line and line.startswith("start_game "):
                    starts[connection] = line.split(" ", 1)[1].split()
            send_heartbeats(connections)
            time.sleep(0.01)
        if len(starts) != len(LOGINS):
            raise TimeoutError(f"only {len(starts)} clients received start_game")

        worlds = {}
        coordinators = {}
        for index, connection in enumerate(connections):
            login = LOGINS[index]
            roster = starts[connection][0].split(";")
            session = Session()
            humans = []
            coordinator = None
            for entry in roster:
                parts = entry.split(",")
                if len(parts) < 3:
                    continue
                player_login = parts[0]
                if player_login == login:
                    client = Coordinator(login, connection, session)
                    coordinator = client
                else:
                    client = RemoteClient(player_login)
                client.alliance = parts[1]
                client.faction = parts[2]
                humans.append(client)
            if coordinator is None or coordinator not in humans:
                raise RuntimeError(f"{login} missing from its own start_game roster")
            if len(humans) != len(LOGINS):
                raise RuntimeError(f"unexpected roster for {login}: {roster}")

            session.humans = humans
            coordinator.interface = StubInterface()
            session.local_client = coordinator

            map_payload = map_lines[connection]
            map_obj = res.unpack_map(map_payload, save=False)
            if map_obj.name != "m2" or map_obj.buffer_name != "m2.txt":
                raise RuntimeError(
                    f"server map is {map_obj.name}/{map_obj.buffer_name}, expected m2/m2.txt"
                )
            seed = int(starts[connection][2])
            world = World([], seed)
            world.load_and_build_map(map_obj)
            session.map = map_obj
            world.populate_map(humans, equivalents=True)
            coordinator.world = world
            session.world = world
            worlds[login] = world
            coordinators[login] = coordinator

        initial = {login: digest_world(world) for login, world in worlds.items()}
        log(f"WORLDS built initial_digests={json.dumps(initial, sort_keys=True)}")
        if len(set(initial.values())) != 1:
            raise RuntimeError("worlds disagree before first turn")
        for login in LOGINS:
            chrono.start("ping")
            chrono.start("update")

        start_wall = time.time()
        world_interval = 0.3
        next_world_update = start_wall + world_interval
        for world in worlds.values():
            threading.Thread(target=world._loop, daemon=True).start()

        last_progress = start_wall
        max_time = 0
        world_updates = 0
        order_packets = 0
        scripted_lines = 0
        sync_errors = 0
        digest_checks = 0
        digest_disagreements = 0
        all_orders_counts = {login: 0 for login in LOGINS}

        while time.time() - start_wall < args.seconds:
            for login in LOGINS:
                one_sync, one_orders = pump_coordinator(coordinators[login])
                sync_errors += one_sync
                all_orders_counts[login] += one_orders

            if time.time() >= next_world_update:
                for login in LOGINS:
                    coordinator = coordinators[login]
                    scripted_lines += scripted_orders(coordinator, worlds[login])
                    if coordinator.orders_are_ready():
                        sent_this_turn = coordinator.com_turn()
                        for player, order in coordinator.get_orders():
                            coordinator.world.queue_command(player, order)
                        coordinator.world.queue_command(None, coordinator.world.update)
                        world_updates += 1
                        if sent_this_turn:
                            order_packets += 1
                next_world_update += world_interval

            send_heartbeats(connections)
            elapsed = time.time() - start_wall
            if elapsed - last_progress >= 60:
                digests = {login: digest_world(world) for login, world in worlds.items()}
                agree = len(set(digests.values())) == 1
                digest_checks += 1
                if not agree:
                    digest_disagreements += 1
                times = [world.time for world in worlds.values()]
                max_time = max(times)
                brief = " ".join(
                    f"{login}={digests[login][:8]}" for login in sorted(digests)
                )
                log(
                    f"PROGRESS elapsed={int(elapsed)}s agree={agree} "
                    f"max_world_time={max_time} time_spread={max(times) - min(times)} "
                    f"world_updates={world_updates} order_packets={order_packets} "
                    f"scripted_lines={scripted_lines} sync_errors={sync_errors} "
                    f"all_orders[{json.dumps(all_orders_counts, sort_keys=True)}] "
                    f"digests[{brief}]"
                )
                last_progress = elapsed
            time.sleep(0.005)

        # Let already-queued simulation frames finish before taking the snapshot.
        deadline = time.time() + 30.0
        while time.time() < deadline:
            times = [world.time for world in worlds.values()]
            if max(times) - min(times) <= 300:
                break
            time.sleep(0.05)

        final_digests = {login: digest_world(world) for login, world in worlds.items()}
        final_times = {login: world.time for login, world in worlds.items()}
        stable_times = len(set(final_times.values())) == 1
        synchronized = (
            len(set(final_digests.values())) == 1
            and stable_times
            and sync_errors == 0
            and digest_disagreements == 0
            and order_packets > 0
            and min(all_orders_counts.values()) > 0
        )
        result = {
            "label": args.label,
            "host": HOST,
            "port": PORT,
            "room_id": game_id,
            "duration_seconds": args.seconds,
            "players": LOGINS,
            "final_digests": final_digests,
            "final_world_times": final_times,
            "synchronized": synchronized,
            "sync_errors": sync_errors,
            "digest_checks": digest_checks,
            "digest_disagreements": digest_disagreements,
            "world_updates": world_updates,
            "order_packets_sent": order_packets,
            "scripted_command_lines": scripted_lines,
            "all_orders_received": all_orders_counts,
        }
        report_path.write_text(
            json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        log("RESULT " + json.dumps(result, sort_keys=True))
        return 0 if synchronized else 2
    except Exception as exc:
        import traceback

        log("TRACEBACK " + traceback.format_exc().replace("\n", " | "))
        log(f"FATAL {type(exc).__name__}: {exc}")
        report_path.write_text(
            json.dumps({"ok": False, "error": str(exc)}, indent=2), encoding="utf-8"
        )
        return 1
    finally:
        for connection in connections:
            try:
                connection.close()
            except Exception:
                pass


if __name__ == "__main__":
    raise SystemExit(main())
