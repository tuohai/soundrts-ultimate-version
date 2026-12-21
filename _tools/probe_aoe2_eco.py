# -*- coding: utf-8 -*-
"""AoE2 jl3: generic economy diagnostic (works on HEAD and on the WIP)."""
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


def safe(fn, default="-"):
    try:
        return fn()
    except Exception as e:
        return f"ERR({type(e).__name__})"


def vil_kind(w):
    orders = getattr(w, "orders", None) or ()
    o = orders[0] if orders else None
    kw = getattr(o, "keyword", None)
    tgt = getattr(o, "target", None)
    if kw != "gather":
        return kw or "idle"
    tn = getattr(tgt, "type_name", None) or getattr(tgt, "resource_type", None)
    if tn in ("wood", "resource2"):
        return "wood"
    if tn in ("farm", "orchard", "pasture", "resource3"):
        return "food"
    return str(tn)


last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 60000:
        continue
    last[0] = t
    r = list(getattr(c, "resources", []) or [])
    vil = [u for u in getattr(c, "_workers", ()) or ()]
    kinds = {}
    for w in vil:
        k = vil_kind(w)
        kinds[k] = kinds.get(k, 0) + 1
    farms = [u for u in getattr(c, "units", ()) or ()
             if getattr(u, "type_name", "") == "farm"]
    bld = sorted(getattr(u, "type_name", "?") for u in getattr(c, "units", ()) or ()
                 if getattr(u, "is_a_building", False))
    upg = list(getattr(c, "upgrades", ()) or ())
    print(f"t={t//1000}s res={[round(x/1000) for x in r[:3]]} vil={len(vil)} "
          f"kinds={kinds} farms={len(farms)} upg={upg}")
    print("     bld=", bld)
    print("     line=%s saving=%s reserve=%s woodcap=%s hold=%s" % (
        getattr(c, "_line_nb", None),
        safe(lambda: c._saving_food_for_age()),
        safe(lambda: c._plan_expensive_wood_reserve(ignore_age_defer=True) // 1000),
        safe(lambda: c._wood_gather_worker_cap(len(vil))),
        safe(lambda: c._should_hold_extra_workers(len(vil), "peasant")),
    ))
