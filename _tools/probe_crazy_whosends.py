"""crazyMod: why does the robot walk into the catapults? (seed 42)

The robot's units walk from sq 2,1 into sq 1,1 (the third player's 120-unit
army with 20 catapults) and die in one hit.  Find out who sent them there.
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
    from soundrts.definitions import VIRTUAL_TIME_INTERVAL, rules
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
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 6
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
zerg = next(c for c in comps if c.faction == "vermine")

from soundrts.worldunit import Soldier

print("=== third player (technique) ===")
third = next(p for p in world.players if getattr(p, "faction", None) == "technique")
print(f"  neutral={third.neutral} units={len(third.units)}")
print(f"  at={Counter(getattr(u.place,'name',None) for u in third.units)}")
print(f"  types={Counter(u.type_name for u in third.units)}")
print(f"  is_enemy(robot)={robot.is_an_enemy(third)}")

print("=== robot enemy presence / menace ===")
next_report = 0
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    if world.time < next_report:
        continue
    next_report += 30000
    arm = [u for u in robot.units
           if isinstance(u, Soldier) and not u.is_a_building]
    # what orders do the combat units have?
    orders = Counter()
    for u in arm:
        for o in getattr(u, "orders", ()) or ():
            tgt = getattr(o, "target", None)
            orders[(getattr(o, "keyword", None),
                    getattr(tgt, "type_name", None),
                    getattr(getattr(tgt, "place", None), "name", None))] += 1
    print(f"t={world.time/1000:>5.0f}s army={len(arm)} "
          f"enemy_presence={[(getattr(p,'id',None), getattr(p.place,'name',None)) for p in getattr(robot,'_enemy_presence',()) or ()]}")
    print(f"    orders={dict(orders)}")
    print(f"    perceived enemy buildings="
          f"{[(b.type_name, getattr(b.place,'name',None)) for b in robot._perceived_enemy_buildings()]}")
