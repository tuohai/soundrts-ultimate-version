"""crazyMod: map connectivity + who owns the 120-unit army at sq 1,2."""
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

world = World([], 3)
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

print("players:")
for p in world.players:
    print(f"  {p} faction={getattr(p,'faction',None)} neutral={getattr(p,'neutral',None)} "
          f"units={len(p.units)}")

sq12 = world.grid["1,2"]
print("units on 1,2:")
for u in sq12.objects:
    print("  ", getattr(u, "type_name", u), "player=", getattr(u, "player", None))

print("exit graph (ground):")
for name in ["0,0", "0,1", "0,2", "1,0", "1,1", "1,2", "2,0", "2,1", "2,2"]:
    sq = world.grid[name]
    nbs = []
    for e in sq.exits:
        o = e.other_side
        if o is None:
            continue
        nbs.append(getattr(o.place, "name", "?"))
    print(f"  {name}: {sorted(nbs)}")
