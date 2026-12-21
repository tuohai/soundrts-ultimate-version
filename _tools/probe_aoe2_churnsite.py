# -*- coding: utf-8 -*-
"""AoE2 jl3: attribute every gather order to its call site."""
from __future__ import annotations

import collections
import logging
import os
import sys
import traceback
import warnings
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

saved = sys.argv
sys.argv = [saved[0] if saved else "probe"]
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    from soundrts import config
    from soundrts.definitions import VIRTUAL_TIME_INTERVAL, rules
    from soundrts.lib.resource import res
    from soundrts.world import World
    from soundrts.worldclient import DummyClient
    from soundrts.worldplayercomputer import Computer
    from soundrts.worldunit.worldcreature import Creature
sys.argv = saved

logging.disable(logging.WARNING)
config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()

MAPNAME = sys.argv[1] if len(sys.argv) > 1 else "jl3.txt"
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 12
SEED = int(sys.argv[3]) if len(sys.argv) > 3 else 42
WHICH = int(sys.argv[4]) if len(sys.argv) > 4 else 0
MAP = ROOT / "mods" / "aoe2" / "multi" / MAPNAME

world = World([], SEED)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * 1000)
world._build_map()

p1 = DummyClient("intermediate")
p1.faction = "britons"
p1.alliance = "1"
p2 = DummyClient("intermediate")
p2.faction = "franks"
p2.alliance = "2"
world.populate_map([p1, p2], random_starts=False, equivalents=True)

comps = [
    x for x in world.players
    if isinstance(x, Computer) and getattr(x, "AI_type", None) == "intermediate"
]
c = comps[WHICH]
print("faction:", getattr(c, "faction", "?"))

sites = collections.Counter()
resets = collections.Counter()
orig = Creature.take_order


def take_order(self, order, *a, **k):
    try:
        if order and str(order[0]) == "gather" and getattr(self, "player", None) is c:
            st = traceback.extract_stack()
            # first frame inside worldplayercomputer
            site = "?"
            for fr in reversed(st[:-1]):
                if "worldplayercomputer" in (fr.filename or ""):
                    site = f"L{fr.lineno}:{fr.name}"
                    break
            sites[site] += 1
            cur = getattr(self, "orders", None)
            cur = cur[0] if cur else None
            old_t = getattr(cur, "target", None)
            if old_t is not None and getattr(old_t, "id", None) != (
                order[1] if len(order) > 1 else None
            ):
                resets[site] += 1
    except Exception:
        pass
    return orig(self, order, *a, **k)


Creature.take_order = take_order

food_hist = []
last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 60000:
        continue
    last[0] = t
    r = list(getattr(c, "resources", []) or [])
    food_hist.append((t // 1000, r[2] // 1000 if len(r) > 2 else 0))
    print(f"t={t//1000}s food={food_hist[-1][1]} wood={r[1]//1000 if len(r)>1 else 0}")

print("\n=== gather order call sites ===")
for k, v in sites.most_common():
    print(f"  {v:6d}  resets={resets[k]:5d}  {k}")

print("\n=== food rate (per min) ===")
for i in range(1, len(food_hist)):
    dt = food_hist[i][0] - food_hist[i - 1][0]
    df = food_hist[i][1] - food_hist[i - 1][1]
    print(f"  {food_hist[i][0]}s  food={food_hist[i][1]:4d}  rate={df*60//dt if dt else 0:+4d}/min")
