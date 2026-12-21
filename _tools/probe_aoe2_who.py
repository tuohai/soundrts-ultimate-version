# -*- coding: utf-8 -*-
"""AoE2 jl3: per-minute breakdown of what every worker is doing."""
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


def describe(w):
    orders = getattr(w, "orders", None) or ()
    o = orders[0] if orders else None
    if o is None:
        return "idle"
    kw = getattr(o, "keyword", None)
    if kw != "gather":
        return kw or "?"
    tgt = getattr(o, "target", None)
    tn = getattr(tgt, "type_name", None) or getattr(tgt, "resource_type", None)
    mode = getattr(o, "mode", None)
    cargo = getattr(w, "cargo", None)
    ctxt = ""
    if cargo:
        ctxt = "+%.0f" % (cargo[1] / 1000.0)
    return f"{tn}/{mode}{ctxt}"


last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 60000:
        continue
    last[0] = t
    r = list(getattr(c, "resources", []) or [])
    vil = list(getattr(c, "_workers", ()) or ())
    kinds = collections.Counter(describe(w) for w in vil)
    units = list(getattr(c, "units", ()) or ())
    farms = [(pos(u), getattr(u, "resource_qty", 0) // 1000,
              getattr(u, "current_production_mode", None),
              getattr(u, "is_producing", False))
             for u in units if getattr(u, "type_name", "") == "farm"]
    bld = collections.Counter(
        getattr(u, "type_name", "?") for u in units
        if getattr(u, "is_a_building", False)
    )
    print(f"t={t//1000}s res={[round(x/1000) for x in r[:3]]} vil={len(vil)}")
    print("   kinds:", dict(kinds))
    print("   farms:", farms)
    print("   bld:", dict(bld))
