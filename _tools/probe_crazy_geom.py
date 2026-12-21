"""crazyMod: inspect the exit geometry of squares 8, 9, 6, 5, 2.

Square 8 = (2,0), 9 = (2,1), 6 = (1,1), 5 = (1,0), 2 = (0,0).
Which exits point where, and does the shortest path from 8 to 2 go via 9?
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
    from soundrts.lib.nofloat import PRECISION as P
    from soundrts.lib.resource import res
    from soundrts.world import World
    from soundrts.worldclient import DummyClient
sys.argv = saved

config.mods = "crazyMod9beta10"
res.set_mods("crazyMod9beta10")
res.load_rules_and_ai()

MAP = ROOT / "mods" / "crazyMod9beta10" / "multi" / "z5.txt"

world = World([], 42)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * P)
world._build_map()

by_id = {sq.id: sq for sq in world.squares}
for sid in ("2", "3", "4", "5", "6", "7", "8", "9", "10"):
    sq = by_id[sid]
    print(f"sq {sid} at ({sq.x},{sq.y}) col={sq.col} row={sq.row}")
    for e in sq.exits:
        os_ = e.other_side
        print(f"    exit -> {os_.place.id if os_ else None} "
              f"({os_.place.x if os_ else '?'},{os_.place.y if os_ else '?'}) "
              f"other_side_obj={os_.place.id if os_ else None}")

# Now compute shortest paths from 8 to 2 and see the route.
sq_by_id = by_id
from soundrts.worldroom import Square
import soundrts.worldroom as wr

# find a helper to list path
print()
print("path 8 -> 2:")
src = by_id["8"]
dst = by_id["2"]
# use _shortest_path_to with a fake player
class FakePlayer:
    def enemy_presence(self, *a, **k):
        return ()
p = FakePlayer()
nxt, dist = src._shortest_path_to(dst, "ground", p)
print(f"  next={nxt!r} dist={dist}")
print(f"  next other_side={getattr(getattr(nxt,'other_side',None),'place',None) and nxt.other_side.place.id}")
