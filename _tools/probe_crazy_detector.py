"""crazyMod: robot AI vs invisible Zerg hatchery — sweep probe.

Verifies that the robot AI notices the hidden (invisible) hatchery and
dispatches its detector units to hunt for it.

Usage: python _tools/probe_crazy_detector.py [minutes] [seed]
"""
from __future__ import annotations

import os
import statistics
import sys
import warnings
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

saved = sys.argv
sys.argv = [saved[0] if saved else "probe"]
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    from soundrts import config
    from soundrts.definitions import VIRTUAL_TIME_INTERVAL
    from soundrts.lib.nofloat import PRECISION as P
    from soundrts.lib.resource import res
    from soundrts.world import World
    from soundrts.worldclient import DummyClient
    from soundrts.worldplayercomputer import Computer
    from soundrts.worldunit import Soldier
sys.argv = saved

config.mods = "crazyMod9beta10"
res.set_mods("crazyMod9beta10")
res.load_rules_and_ai()

MAP = ROOT / "mods" / "crazyMod9beta10" / "multi" / "z5.txt"
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 20
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 42


def run(seed):
    world = World([], seed)
    world._parse_map(MAP.read_text(encoding="utf-8"))
    world.square_width = int(world.square_width * P)
    world._build_map()
    clients = []
    for i, fac in enumerate(["vermine", "robotique"], start=1):
        c = DummyClient("intermediate")
        c.faction = fac
        c.alliance = str(i)
        clients.append(c)
    world.populate_map(clients, random_starts=False, equivalents=True)
    comps = [
        p
        for p in world.players
        if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
    ]
    robot = next(c for c in comps if c.faction == "robotique")
    zerg = next(c for c in comps if c.faction == "vermine")

    first_sweep = None
    first_detect = None
    hatchery_found = None
    max_detectors = 0
    enemy_visible_ticks = 0

    for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
        world.update()
        t = world.time
        if robot._sweeping_for_hidden_enemy() and first_sweep is None:
            first_sweep = t
        n_det = len(robot._sweep_detector_units())
        max_detectors = max(max_detectors, n_det)
        # Did the robot ever perceive the invisible hatchery?
        for u in robot.perception:
            if getattr(u, "type_name", "") == "couveuse":
                if first_detect is None:
                    first_detect = t
        if robot._enemy_presence:
            enemy_visible_ticks += 1
        # Is the Zerg still alive?
        zerg_alive = any(
            getattr(u, "type_name", "") in ("couveuse", "pouponniere", "souche")
            for u in zerg.units
        )
        if zerg_alive:
            hatchery_found = t
    return {
        "first_sweep_s": (first_sweep / 1000) if first_sweep else None,
        "first_detect_s": (first_detect / 1000) if first_detect else None,
        "hatchery_alive_until_s": (hatchery_found / 1000) if hatchery_found else None,
        "max_detectors": max_detectors,
        "enemy_visible_ticks": enemy_visible_ticks,
        "zerg_units_left": len(zerg.units),
        "robot_units": len(robot.units),
    }


res_ = run(SEED)
print(f"seed={SEED}")
for k, v in res_.items():
    print(f"  {k}: {v}")
