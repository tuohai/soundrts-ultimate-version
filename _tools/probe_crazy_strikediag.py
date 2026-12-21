"""crazyMod: why is the strike force empty? (seed 42)

Replicates probe_crazy_seeds.py exactly, then inspects every robot unit
against each filter of _hidden_enemy_strike_units().
"""
from __future__ import annotations

import os
import sys
import warnings
from collections import Counter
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
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 30
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 42

INVISIBLE = ("couveuse", "pouponniere", "termitiere", "laboratoire_larvaire",
             "fertiliseur_transgenetique")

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
    p for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]
robot = next(c for c in comps if c.faction == "robotique")
zerg = next(c for c in comps if c.faction == "vermine")

first_detect = None
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    inv = [u for u in zerg.units if u.is_a_building and u.type_name in INVISIBLE]
    if inv and any(h in robot.detected_units for h in inv):
        if first_detect is None:
            first_detect = t
    if first_detect is not None and not inv:
        break

print(f"=== end of run t={world.time/1000:.0f}s ===")
targets = robot._hidden_enemy_attack_targets()
print(f"targets: {[(b.type_name, b.place.id, b.hp) for b in targets]}")
print(f"strike units: {[u.type_name for u in robot._hidden_enemy_strike_units()]}")

# Which filter kills each unit?
reasons = Counter()
per_type = {}
for u in list(robot.units) + list(robot._idle_fighters):
    if getattr(u, "is_a_building", False):
        reasons["building"] += 1
        continue
    if getattr(u, "is_inside", False):
        reasons["inside"] += 1
        continue
    if robot._is_livestock_unit(u):
        reasons["livestock"] += 1
        continue
    if not isinstance(u, Soldier):
        reasons["not_soldier"] += 1
        per_type.setdefault(u.type_name, Counter())["not_soldier"] += 1
        continue
    if not getattr(u, "speed", 0):
        reasons["no_speed"] += 1
        continue
    if not (getattr(u, "mdg", 0) or getattr(u, "rdg", 0)):
        reasons["no_damage"] += 1
        per_type.setdefault(u.type_name, Counter())["no_damage"] += 1
        continue
    reach = []
    for tt in targets:
        try:
            reach.append(robot._unit_can_reach(u, getattr(tt, "place", None)))
        except Exception as e:
            reach.append(f"ERR:{e}")
    if any(r is True for r in reach):
        reasons["REACHABLE"] += 1
        per_type.setdefault(u.type_name, Counter())["reachable"] += 1
    else:
        reasons["cannot_reach"] += 1
        per_type.setdefault(u.type_name, Counter())["cannot_reach"] += 1

print(f"filter reasons: {reasons}")
print(f"per type: {dict(per_type)}")
print(f"robot types: {Counter(u.type_name for u in robot.units)}")
print(f"robot places: {Counter(getattr(u.place, 'id', None) for u in robot.units)}")

# Is the enemy base square reachable at all from sq 8?
for sq in ("2", "8", "7", "6"):
    place = robot.world.grid.get(sq) if hasattr(robot.world, "grid") else None
    print(f"  grid[{sq}] = {place}")

# What does the pathfinder say for a representative unit?
soldiers = [u for u in robot.units
             if isinstance(u, Soldier) and getattr(u, "speed", 0)]
if soldiers and targets:
    u = soldiers[0]
    dest = targets[0].place
    try:
        path = u.place.shortest_path_to(
            dest, robot, plane="ground", places=True, avoid=False
        )
        print(f"  ground path from sq {u.place.id} to sq {dest.id}: "
              f"{[getattr(p, 'id', None) for p in path] if path else path}")
    except Exception as e:
        print(f"  ground path error: {e}")

# Detectors
print(f"detector units: {[(u.type_name, getattr(u.place, 'id', None)) for u in robot._sweep_detector_units()]}")
print(f"_detector_units raw: {[(u.type_name, getattr(u, 'is_a_detector', None), getattr(u, 'speed', 0)) for u in getattr(robot, '_detector_units', ()) or ()]}")
print(f"mobile detector candidates: {robot._mobile_detector_candidates()}")
print(f"modulateur_de_signal count: {robot.nb('modulateur_de_signal')}")
print(f"usine_robotique count: {robot.nb('usine_robotique')}")
