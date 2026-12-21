# -*- coding: utf-8 -*-
"""AoE2 jl3: where does the harvested food go? (stockpile vs building buffers vs cargo)"""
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
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 14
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

last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 60000:
        continue
    last[0] = t
    r = list(getattr(c, "resources", []) or [])
    farm_total = 0
    buffers = []
    for u in getattr(c, "units", ()) or ():
        if not getattr(u, "is_a_building", False):
            continue
        tn = getattr(u, "type_name", "?")
        q = getattr(u, "resource_qty", None)
        st = getattr(u, "storable_resource_types", ()) or ()
        if tn in ("farm", "pasture") or getattr(u, "auto_cultivate", 0):
            farm_total += (q or 0)
        elif q:
            buffers.append(f"{tn}@{getattr(u.place,'x',0)},{getattr(u.place,'y',0)}"
                           f"={q//1000}/{getattr(u,'resource_volume_max',0)//1000}"
                           f"({','.join(st)})")
    cargo = 0
    cargo_n = 0
    for w in getattr(c, "_workers", ()) or ():
        cg = getattr(w, "cargo", None)
        if cg:
            cargo += cg[1]
            cargo_n += 1
    print(f"t={t//1000}s stock(g,w,f)={[round(x/1000) for x in r[:3]]} "
          f"farmbuf={farm_total//1000} cargo={cargo//1000}({cargo_n}) "
          f"buffers={buffers}")
