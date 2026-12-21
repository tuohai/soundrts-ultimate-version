# -*- coding: utf-8 -*-
"""AoE2 jl3: log farm auto-cultivate orders and worker assignment per farm."""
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

# log farm orders
from soundrts.worldunit.worldcreature import Building  # noqa: E402

_orig_take = Building.take_order


def take_order(self, order, *a, **k):
    tn = getattr(self, "type_name", "?")
    if tn in ("farm", "mill", "frank_mill", "lumbermill"):
        print(f"    t={world.time//1000}s {tn}@{getattr(self.place,'x',None)},"
              f"{getattr(self.place,'y',None)} ORDER {list(order)} "
              f"wood={getattr(self.player,'resources',[0,0])[1]//1000} "
              f"mode={getattr(self,'current_production_mode',None)!r}")
    return _orig_take(self, order, *a, **k)


Building.take_order = take_order

last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 60000:
        continue
    last[0] = t
    for c in comps:
        farms = [
            u for u in getattr(c, "units", ()) or ()
            if getattr(u, "type_name", "") == "farm"
        ]
        if not farms:
            continue
        res = [round(x / 1000) for x in getattr(c, "resources", [])]
        print(f"t={t//1000}s {getattr(c,'faction','?')} res={res} "
              f"vil={len([u for u in c.units if getattr(u,'type_name','') in ('peasant','frank_villager')])}")
        for f in farms:
            print("    farm@(%s,%s) qty=%s mode=%r prod=%r orders=%s" % (
                getattr(f.place, "x", None), getattr(f.place, "y", None),
                getattr(f, "resource_qty", None),
                getattr(f, "current_production_mode", None),
                getattr(f, "is_producing", None),
                [getattr(o, "keyword", None) for o in (getattr(f, "orders", None) or ())],
            ))
