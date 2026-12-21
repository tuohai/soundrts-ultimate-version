# -*- coding: utf-8 -*-
"""AoE2 jl3: how much gather-order churn does the AI cause, and what food rate?"""
from __future__ import annotations

import collections
import logging
import os
import sys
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

stats = collections.Counter()
orig = Creature.take_order


def take_order(self, order, *a, **k):
    try:
        if order and str(order[0]) == "gather":
            owner = getattr(self, "player", None)
            if owner is c:
                stats["gather_orders"] += 1
                tgt = getattr(self, "orders", None)
                tgt = tgt[0] if tgt else None
                old_t = getattr(tgt, "target", None)
                new_id = order[1] if len(order) > 1 else None
                if old_t is not None and getattr(old_t, "id", None) == new_id:
                    stats["gather_same_target"] += 1
                else:
                    stats["gather_new_target"] += 1
                if old_t is not None:
                    stats["gather_reset"] += 1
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
    food = r[2] if len(r) > 2 else 0
    food_hist.append((t // 1000, food // 1000))
    vil = list(getattr(c, "_workers", ()) or ())
    nfood = 0
    for w in vil:
        orders = getattr(w, "orders", None) or ()
        o = orders[0] if orders else None
        if o is not None and getattr(o, "keyword", None) == "gather":
            tn = getattr(o.target, "type_name", None) or getattr(
                o.target, "resource_type", None
            )
            if tn in ("farm", "orchard", "pasture", "resource3"):
                nfood += 1
    print(
        f"t={t//1000}s food={food//1000} wood={r[1]//1000 if len(r)>1 else 0} "
        f"vil={len(vil)} fooders={nfood} "
        f"gather={stats['gather_orders']} same={stats['gather_same_target']} "
        f"new={stats['gather_new_target']} reset={stats['gather_reset']} "
        f"farms={sum(1 for u in (getattr(c,'units',()) or ()) if getattr(u,'type_name','')=='farm')}"
    )
