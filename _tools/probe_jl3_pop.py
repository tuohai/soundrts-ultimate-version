# -*- coding: utf-8 -*-
"""jl3 (aoe2): why does the AI stay at 6-11 villagers?

Prints population cap, houses, pending peasant training, and the plan
progress for the intermediate AIs.
"""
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

MAP = ROOT / "mods" / "aoe2" / "multi" / "jl3.txt"

world = World([], 42)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * PRECISION)
world._build_map()
clients = []
for i, fac in enumerate(["britons", "franks", "chinese", "mongols"]):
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

last = -1
while world.time < 12 * 60 * 1000:
    world.update()
    if world.time - last < 60 * 1000:
        continue
    last = world.time
    for c in comps:
        types = Counter(getattr(u, "type_name", "?") for u in c.units)
        houses = types.get("house", 0) + types.get("brit_house", 0)
        pop = sum(
            n
            for k, n in types.items()
            if "villager" in k or k == "peasant" or "herdsman" in k
        )
        trains = []
        for u in c.units:
            for o in getattr(u, "orders", ()) or ():
                if getattr(o, "keyword", None) == "train":
                    trains.append(getattr(getattr(o, "type", None), "__name__", "?"))
        print(
            f"t={world.time // 60000:2d}m {c.faction:8s} pop={pop:2d} houses={houses} "
            f"f={c.resources[2] // 1000:4d} w={c.resources[1] // 1000:4d} "
            f"line={getattr(c, '_line_nb', '?'):2d} "
            f"up={list(getattr(c, 'upgrades', ()) or ())} "
            f"trains={trains} "
            f"types={ {k: v for k, v in types.items() if k in ('house', 'town_center', 'mill', 'barracks', 'lumbermill')} }"
        )
    print()
