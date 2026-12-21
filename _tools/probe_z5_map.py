"""Print the z5 map adjacency and the ground/air routes between the two bases."""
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
    from soundrts.definitions import rules
    from soundrts.lib.nofloat import PRECISION as P
    from soundrts.lib.resource import res
    from soundrts.world import World
    sys.argv = saved

config.mods = "crazyMod9beta10"
res.set_mods("crazyMod9beta10")
res.load_rules_and_ai()

MAP = ROOT / "mods" / "crazyMod9beta10" / "multi" / "z5.txt"

world = World([], 5)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * P)
world._build_map()

grid = world.grid
names = [k for k in grid.keys() if isinstance(k, str)]
print("squares:", sorted(names))
for name in sorted(names):
    sq = grid[name]
    nb = []
    for other in grid.values():
        if other is sq:
            continue
        if sq in getattr(other, "neighbors", ()):
            nb.append(getattr(other, "name", "?"))
    print(f"  {name}: neighbors={sorted(nb)} "
          f"ground={getattr(sq, 'is_ground', None)} "
          f"water={getattr(sq, 'is_water', None)}")

robot = grid["2,0"]
zerg = grid["0,0"]
neutral = grid["1,2"]

for plane in ("ground", "air"):
    p = robot.shortest_path_to(zerg, None, plane=plane, places=True)
    print(f"route {plane}: {[getattr(x, 'name', '?') for x in (p or [])]}")
