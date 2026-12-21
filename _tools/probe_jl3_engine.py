# -*- coding: utf-8 -*-
"""jl3: farm-level food engine diagnostics for one intermediate AI."""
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
    from soundrts.worldclient import DirectClient, DummyClient
    from soundrts.worldplayercomputer import Computer

sys.argv = saved

MAP = ROOT / "mods" / "aoe2" / "multi" / "jl3.txt"


class _StubInterface:
    def queue_srv_event(self, *a, **k):
        pass

    def __getattr__(self, n):
        return lambda *a, **k: None


world = World([], 42)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * PRECISION)
world._build_map()
human = DirectClient("idle_human", None)
human.faction = "britons"
human.alliance = "1"
human.interface = _StubInterface()
clients = [human]
for i, fac in enumerate(["franks", "chinese", "mongols"]):
    c = DummyClient("intermediate")
    c.faction = fac
    c.alliance = str(i + 2)
    clients.append(c)
world.populate_map(clients, random_starts=False, equivalents=True)

comps = [
    p
    for p in world.players
    if isinstance(p, Computer) and getattr(p.client, "AI_type", None) == "intermediate"
]
TARGET = [c for c in comps if c.faction == "franks"][0]

MINUTE = 60 * 1000
next_mark = 3 * MINUTE
prev_food = 0
while world.time < 14 * MINUTE:
    world.update()
    if world.time >= next_mark:
        m = next_mark // MINUTE
        r = list(getattr(TARGET, "resources", []) or [])
        food = r[2] // 1000 if len(r) > 2 else 0
        modes = Counter()
        cargos = Counter()
        for u in getattr(TARGET, "_workers", ()) or ():
            orders = getattr(u, "orders", None) or ()
            o = orders[0] if orders else None
            kw = getattr(o, "keyword", None)
            idx = TARGET._target_resource_index(getattr(o, "target", None))
            mode = getattr(o, "mode", None)
            modes[(kw, idx, mode)] += 1
            cargo = getattr(u, "cargo", None)
            if cargo:
                cargos[cargo[0]] += int(cargo[1] or 0) // 1000
        farms = [
            u
            for u in getattr(TARGET, "units", []) or []
            if getattr(u, "type_name", None) == "farm"
        ]
        fq = sorted(getattr(f, "resource_qty", 0) // 1000 for f in farms)
        print(f"=== {m}m food={food} (delta {food-prev_food}/min) ===")
        print(f"  farms={len(farms)} qty={fq}")
        print(f"  worker modes: {dict(modes)}")
        print(f"  cargo: {dict(cargos)}")
        print(
            f"  cultivate_missing_wood={TARGET._cultivate_missing_wood()//1000} "
            f"farm_need={TARGET._farm_engine_wood_need()//1000} "
            f"target_farms={TARGET._target_resource_building_count(2)}"
        )
        sys.stdout.flush()
        prev_food = food
        next_mark += MINUTE
