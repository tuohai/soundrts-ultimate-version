# -*- coding: utf-8 -*-
"""jl1 (aoe2): watch the intermediate AI's resources and food engine."""
from __future__ import annotations

import logging
import os
import sys
import warnings
from collections import Counter, defaultdict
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
print("square_width", world.square_width)

last = -1
while world.time < 20 * 60 * 1000:
    world.update()
    if world.time - last < 60 * 1000:
        continue
    last = world.time
    for c in comps:
        rs = c.resources
        units = Counter(getattr(u, "type_name", "?") for u in c.units)
        farms = [
            u for u in c.units if getattr(u, "auto_cultivate", 0)
        ]
        fstock = [getattr(u, "resource_qty", 0) for u in farms]
        researching = [
            getattr(r, "type_name", "?")
            for r in getattr(c, "researching", ()) or ()
        ]
        print(
            f"t={world.time // 60000:2d}m {c.faction:8s} "
            f"g={rs[0]:5d} w={rs[1]:5d} f={rs[2]:5d} s={rs[3]:4d} | "
            f"farms={fstock} res={researching} | "
            f"pop={units.get('villager', 0) + units.get('frank_villager', 0) + units.get('brit_villager', 0)} "
            f"vill={units.get('villager', 0)}{units.get('frank_villager', 0)}{units.get('brit_villager', 0)} "
            f"trainer={units.get('barracks', 0)}{units.get('frank_barracks', 0)}"
        )
    print()
