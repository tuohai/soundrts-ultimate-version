"""crazyMod: map square ids to names; where did the robot's army die?"""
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

print("=== square id -> name / x,y ===")
for sq in sorted(world.grid.values(), key=lambda s: getattr(s, "id", 0)):
    print(f"  id={getattr(sq,'id',None)} name={getattr(sq,'name',None)!r} "
          f"x={getattr(sq,'x',0)} y={getattr(sq,'y',0)}")

print("=== neutral player units (computer_only at b3) ===")
for p in world.players:
    if getattr(p, "neutral", False):
        print(f"  player id={p.id} units={Counter(u.type_name for u in getattr(p,'units',()) or ())} "
              f"places={Counter(getattr(u.place,'name',None) for u in getattr(p,'units',()) or ())}")

print("=== who owns which starting square ===")
for p in world.players:
    b = [u for u in getattr(p, "units", ()) or () if getattr(u, "is_a_building", False)]
    print(f"  {getattr(p,'faction',None)}: {Counter((u.type_name, getattr(u.place,'name',None)) for u in b)}")

print("=== robot deaths per square NAME ===")
from soundrts.worldunit import Soldier
prev = {u.id: u for u in robot.units
        if isinstance(u, Soldier) and not u.is_a_building}
deaths = Counter()
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    cur = {u.id: u for u in robot.units
           if isinstance(u, Soldier) and not u.is_a_building}
    for uid in prev:
        if uid not in cur:
            u = prev[uid]
            deaths[(u.type_name, getattr(u.place, "name", None),
                    getattr(u.place, "id", None))] += 1
    prev = cur
for k, v in deaths.most_common(20):
    print(f"  {k}: {v}")
print("total:", sum(deaths.values()))
