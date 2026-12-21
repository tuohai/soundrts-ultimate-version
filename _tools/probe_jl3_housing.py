# -*- coding: utf-8 -*-
"""jl3 (aoe2): population / housing diagnosis for the intermediate AIs."""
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
while world.time < 14 * 60 * 1000:
    world.update()
    if world.time - last < 60 * 1000:
        continue
    last = world.time
    for c in comps:
        types = Counter(getattr(u, "type_name", "?") for u in c.units)
        workers = list(getattr(c, "_workers", ()) or ())
        houses = c._housing_type_names()
        house_types = [h for h in houses if types.get(h)]
        print(
            f"t={world.time // 60000:2d}m {c.faction:8s} "
            f"avail={c.available_population} used={c.used_population} "
            f"head={c._population_headroom()} "
            f"nworkers={len(workers)} houses={house_types} "
            f"nb_workers_to_get={getattr(c, 'nb_workers_to_get', '?')} "
            f"hold={c._should_hold_extra_workers(len(workers), c._primary_worker_type_name())} "
            f"reserve_wood={c._plan_expensive_wood_reserve(ignore_age_defer=True)} "
            f"farm_w={c._age_up_farm_wood_reserve()} "
            f"w={c.resources[1] // 1000} f={c.resources[2] // 1000}"
        )
    print()
