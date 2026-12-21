# -*- coding: utf-8 -*-
"""jl1 (aoe2): measure the food worker's walk/gather split and the distances."""
from __future__ import annotations

import logging
import os
import sys
import warnings
from collections import Counter
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

logging.getLogger().setLevel(logging.CRITICAL)
for _n in ("warning", "info", "debug", "error"):
    setattr(logging, _n, lambda *a, **k: None)

saved = sys.argv
sys.argv = [sys.argv[0]]
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    from soundrts import config

    config.debug_mode = 0
    config.mods = "aoe2"
    from soundrts.lib.resource import res

    res.set_mods("aoe2")
    res.load_rules_and_ai()
    from soundrts.lib.nofloat import PRECISION
    from soundrts.world import World
    from soundrts.worldclient import DummyClient
    from soundrts.worldplayercomputer import Computer

sys.argv = saved

MAP = ROOT / "mods" / "aoe2" / "multi" / "jl1.txt"

world = World([], 42)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * PRECISION)
world._build_map()
clients = []
for i, fac in enumerate(["britons", "franks"]):
    c = DummyClient("intermediate")
    c.faction = fac
    c.alliance = str(i + 1)
    clients.append(c)
world.populate_map(clients, random_starts=False, equivalents=True)

comps = [
    p
    for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]
print("square_width", world.square_width, "= tiles", world.square_width // PRECISION)


def xy(place):
    return (place.x, place.y) if place is not None else None


modes = Counter()
last = -1
while world.time < 8 * 60 * 1000:
    world.update()
    for c in comps:
        for u in getattr(c, "_workers", ()) or ():
            orders = getattr(u, "orders", None) or ()
            o = orders[0] if orders else None
            kw = getattr(o, "keyword", None) if o else None
            if kw != "gather":
                continue
            tgt = getattr(o, "target", None)
            if getattr(tgt, "resource_type", None) != "resource3":
                continue
            modes[(c.faction, getattr(o, "mode", None) or "?")] += 1
    if world.time - last < 60 * 1000:
        continue
    last = world.time
    for c in comps:
        tc = None
        mill = None
        farms = []
        for u in c.units:
            tn = getattr(u, "type_name", "")
            if tn in ("town_center", "brit_town_center", "frank_town_center"):
                tc = u
            elif "mill" in tn:
                mill = u
            elif getattr(u, "auto_cultivate", 0):
                farms.append(u)
        print(f"t={world.time // 60000}m {c.faction} TC={xy(tc.place)} mill={xy(mill.place) if mill else None}")
        for f in farms:
            print(f"    farm {xy(f.place)} qty={getattr(f, 'resource_qty', 0)}")
        # worker -> farm distance
        for u in getattr(c, "_workers", ()) or ():
            orders = getattr(u, "orders", None) or ()
            o = orders[0] if orders else None
            if o is None or getattr(o, "keyword", None) != "gather":
                continue
            tgt = getattr(o, "target", None)
            if getattr(tgt, "resource_type", None) != "resource3":
                continue
            tp = getattr(tgt, "place", None)
            wp = getattr(u, "place", None)
            if tp is None or wp is None:
                continue
            d = abs(tp.x - wp.x) + abs(tp.y - wp.y)
            print(
                f"    worker {xy(wp)} -> {getattr(tgt, 'type_name', '?')} {xy(tp)} "
                f"dist={d} mode={getattr(o, 'mode', None)}"
            )

print()
for k, v in sorted(modes.items()):
    print(k, v)
