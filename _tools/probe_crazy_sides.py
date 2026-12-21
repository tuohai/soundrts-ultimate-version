"""crazyMod: identify which squares belong to which player, and where the
robotique base actually is (the map has starting_squares a1 c1).

square ids: 2=(0,0) 3=(0,1) 4=(0,2) 5=(1,0) 6=(1,1) 7=(1,2)
             8=(2,0) 9=(2,1) 10=(2,2)
a1 = col 0 row 0 = id 2 ; c1 = col 2 row 0 = id 8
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
SEED = int(sys.argv[2]) if len(sys.argv) else 42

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

for p in world.players:
    print(f"player {p.id} faction={getattr(p,'faction',None)} "
          f"alliance={getattr(p,'alliance',None)}")
    for u in list(p.units)[:6]:
        if getattr(u, "is_a_building", False):
            print(f"    {u.type_name} sq={getattr(u.place,'id',None)}")
    print(f"    buildings: "
          f"{[ (u.type_name, getattr(u.place,'id',None)) for u in p.units if getattr(u,'is_a_building',False)][:6]}")
