"""crazyMod: what lives in each square of z5.txt (the 3x3 grid)?

We know the AI's attackers die at square 6. This lists every object per
square so we can see who is shooting them.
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

clients = []
for i, fac in enumerate(["vermine", "robotique"], start=1):
    c = DummyClient("intermediate")
    c.faction = fac
    c.alliance = str(i)
    clients.append(c)
world.populate_map(clients, random_starts=False, equivalents=True)

for sq in world.squares:
    objs = list(getattr(sq, "objects", ()) or ())
    cnt = Counter()
    owners = Counter()
    for o in objs:
        cnt[getattr(o, "type_name", type(o).__name__)] += 1
        p = getattr(o, "player", None)
        owners[getattr(p, "faction", "?") if p else "none"] += 1
    print(f"sq {sq.id} ({sq.x},{sq.y}) n={len(objs)}")
    for k, v in cnt.most_common(12):
        print(f"      {k}: {v}")
    print(f"      owners: {dict(owners)}")
