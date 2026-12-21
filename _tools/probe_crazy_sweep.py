"""crazyMod: does the robot AI's detector sweep find the invisible hatchery?

Reports, over time: how close the nearest detector gets to the invisible
Zerg hatchery, and whether the hatchery ever enters the robot's perception
(detected) or gets destroyed.

Usage: python _tools/probe_crazy_sweep.py [minutes] [seed]
"""
from __future__ import annotations

import os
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
    from soundrts.lib.nofloat import PRECISION as P, square_of_distance
    from soundrts.lib.resource import res
    from soundrts.world import World
    from soundrts.worldclient import DummyClient
    from soundrts.worldplayercomputer import Computer
sys.argv = saved

config.mods = "crazyMod9beta10"
res.set_mods("crazyMod9beta10")
res.load_rules_and_ai()

MAP = ROOT / "mods" / "crazyMod9beta10" / "multi" / "z5.txt"
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 20
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 42

world = World([], SEED)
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


def hatcheries():
    return [
        u for u in zerg.units
        if getattr(u, "type_name", "") in ("couveuse", "pouponniere", "termitiere")
    ]


first_sweep = None
first_detect = None
min_dist = None
min_dist_at = None
det_seen = 0
max_det_raw = 0
max_det_alive = 0
next_report = 0
print(f"{'t(s)':>7} {'hatch':>6} {'detRaw':>6} {'detAlive':>8} {'sweep':>6} "
      f"{'minDist':>10} {'perceived':>9}")
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time

    det_raw = [u for u in robot.units if getattr(u, "is_a_detector", False)]
    max_det_raw = max(max_det_raw, len(det_raw))
    detectors = robot._sweep_detector_units()
    max_det_alive = max(max_det_alive, len(detectors))
    if robot._sweeping_for_hidden_enemy() and first_sweep is None:
        first_sweep = t
    for h in hatcheries():
        if h in robot.detected_units:
            if first_detect is None:
                first_detect = t
        for d in detectors:
            dist = square_of_distance(d.x, d.y, h.x, h.y)
            if min_dist is None or dist < min_dist:
                min_dist = dist
                min_dist_at = t
    if detectors and any(h in robot.detected_units for h in hatcheries()):
        det_seen += 1

    if t < next_report:
        continue
    next_report += 120000
    perceived = sum(
        1 for o in robot.perception
        if robot.is_an_enemy(o) and getattr(o, "type_name", "") in
        ("couveuse", "pouponniere", "termitiere")
    )
    md = f"{min_dist:.0f}" if min_dist is not None else "---"
    print(
        f"{t/1000:>7.0f} {len(hatcheries()):>6} {len(det_raw):>6} {len(detectors):>8} "
        f"{str(robot._sweeping_for_hidden_enemy()):>6} {md:>10} {perceived:>9}"
    )

print()
print(f"first_sweep_s: {(first_sweep/1000) if first_sweep else None}")
print(f"first_detect_s: {(first_detect/1000) if first_detect else None}")
print(f"min_dist_to_hatchery: {min_dist} (at {min_dist_at/1000 if min_dist_at else None}s)")
print(f"ticks_with_hatchery_detected: {det_seen}")
print(f"max_detector_units_built: {max_det_raw}  max_alive: {max_det_alive}")
print(f"zerg_units_left: {len(zerg.units)}  robot_units: {len(robot.units)}")
