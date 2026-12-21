# -*- coding: utf-8 -*-
"""AoE2 jl3: where are the farms, and where do their farmers deliver?"""
from __future__ import annotations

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
SW = world.square_width


def pos(u):
    p = getattr(u, "place", None)
    return (getattr(p, "x", None), getattr(p, "y", None)) if p else None


def sqdist(a, b):
    if not a or not b:
        return None
    return ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5 / SW


last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 120000:
        continue
    last[0] = t
    farms = [u for u in getattr(c, "units", ()) or ()
             if getattr(u, "type_name", "") == "farm"]
    mills = [u for u in getattr(c, "units", ()) or ()
             if getattr(u, "type_name", "") in ("mill", "frank_mill", "town_center")]
    tcs = [u for u in getattr(c, "units", ()) or ()
           if getattr(u, "type_name", "") == "town_center"]
    print(f"t={t//1000}s farms={[(pos(f), getattr(f,'resource_qty',0)//1000, getattr(f,'current_production_mode',None)) for f in farms]}")
    for m in mills:
        print("    dropoff", getattr(m, "type_name", "?"), pos(m))
    # farmer -> farm distance and its order target
    for w in list(getattr(c, "_workers", ()) or ()):
        orders = getattr(w, "orders", None) or ()
        o = orders[0] if orders else None
        if o is None or getattr(o, "keyword", None) != "gather":
            continue
        tgt = getattr(o, "target", None)
        tn = getattr(tgt, "type_name", None) or getattr(tgt, "resource_type", None)
        if tn not in ("farm", "orchard", "pasture", "resource3"):
            continue
        tp = getattr(tgt, "place", None)
        tpos = (getattr(tp, "x", None), getattr(tp, "y", None)) if tp else None
        print("    farmer at", pos(w), "-> farm", tpos,
              "dist_sq=%.2f" % (sqdist(pos(w), tpos) or -1),
              "mode=", getattr(o, "mode", None),
              "cargo=", getattr(w, "cargo", None))
