"""crazyMod: why does gather() fail with 4.9M resources? (seed 42)

missing_resources(cost) returned [0] while resources = [6000, 4919000],
so cost[0] > 6000.  Print the real cost tuples and the resource layout.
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
sys.argv = saved

config.mods = "crazyMod9beta10"
res.set_mods("crazyMod9beta10")
res.load_rules_and_ai()

MAP = ROOT / "mods" / "crazyMod9beta10" / "multi" / "z5.txt"
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 30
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
    p for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]
robot = next(c for c in comps if c.faction == "robotique")

for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()

from soundrts.definitions import rules

print(f"=== t={world.time/1000:.0f}s ===")
print(f"resources: {robot.resources}  nb types={len(robot.resources)}")
print(f"world.resource_types / nb_of_resource_types:")
try:
    print(f"  rules.get('parameters','nb_of_resource_types') = "
          f"{rules.get('parameters', 'nb_of_resource_types')}")
except Exception as e:
    print(f"  ERR {e}")
for name in ("tireur_magnetique", "canon_magnetique", "capteur_mobile", "drone",
             "geek", "usine_robotique", "garage", "tour_laser"):
    cls = rules.unit_class(name)
    print(f"  {name}: cost={cls.cost!r} pop={cls.population_cost!r} "
          f"missing={robot.missing_resources(cls.cost)}")

print("\n--- what the 'get' line asks for ---")
print(f"  robot.nb('usine_robotique') = {robot.nb('usine_robotique')}")

print("\n--- worker gather orders? ---")
from soundrts.worldunit import Worker
cnt = Counter()
for w in robot.units:
    if isinstance(w, Worker):
        for o in getattr(w, "orders", ()) or ():
            cnt[getattr(o, "keyword", None)] += 1
print(f"  worker order keywords: {cnt}")

print("\n--- deposits on the map for the robot ---")
for p in world.players:
    if p is not robot:
        continue
    for u in p.units:
        if getattr(u, "is_a_building", False):
            continue
        if getattr(u, "type_name", "") not in ("geek",):
            continue
        break
print(f"  robot._workers = {len(getattr(robot, '_workers', ()) or ())}")
