"""crazyMod: where are the goldmines/woods? (seed 42)

The map declares "goldmines 100 a1 c1" and "woods 100 a1 c1", but no
player owns a Deposit.  Look at the square objects instead.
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

from soundrts.worldresource import Deposit

next_report = 0
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    if world.time < next_report:
        continue
    next_report += 240000
    print(f"--- t={world.time/1000:.0f}s res={robot.resources} ---")
    for sq in world.grid.values():
        objs = getattr(sq, "objects", None) or ()
        deps = [o for o in objs if isinstance(o, Deposit)]
        if deps:
            print(f"  sq {sq.id}: {[(d.type_name, d.qty, getattr(d,'resource_type',None)) for d in deps]}")
    # also the neutral player
    for p in world.players:
        n = sum(1 for u in getattr(p, "units", ()) or () if isinstance(u, Deposit))
        if n:
            print(f"  player {getattr(p,'faction',None)} has {n} deposits")

print("=== final ===")
print(f"robot resources={robot.resources}")
print(f"all deposits on map:")
for sq in world.grid.values():
    for o in getattr(sq, "objects", None) or ():
        if isinstance(o, Deposit):
            print(f"  sq {sq.id}: {o.type_name} qty={o.qty} owner={getattr(o,'player',None)}")
