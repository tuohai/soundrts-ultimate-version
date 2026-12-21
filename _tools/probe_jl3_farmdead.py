# -*- coding: utf-8 -*-
"""jl3: why are the farms dead?  Inspect farm attributes + the guards."""
from __future__ import annotations

import logging
import os
import sys
import warnings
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
next_mark = 90 * 1000
seen_farm = False
while world.time < 8 * MINUTE:
    world.update()
    if world.time >= next_mark:
        m = next_mark // MINUTE
        r = list(getattr(TARGET, "resources", []) or [])
        wood = r[1] // 1000 if len(r) > 1 else 0
        food = r[2] // 1000 if len(r) > 2 else 0
        farms = [
            u
            for u in getattr(TARGET, "units", []) or []
            if getattr(u, "type_name", None) == "farm"
        ]
        f0 = farms[0] if farms else None
        print(f"--- {m:.1f}m wood={wood} food={food} farms={len(farms)}")
        if f0 is not None:
            print(
                f"    farm0: qty={getattr(f0,'resource_qty',None)} "
                f"volmax={getattr(f0,'resource_volume_max',None)} "
                f"cpmode={getattr(f0,'current_production_mode',None)} "
                f"producing={getattr(f0,'is_producing',False)} "
                f"orders={getattr(f0,'orders',None)} "
                f"prod_cost={getattr(f0,'production_cost',None)} "
                f"prod_qty={getattr(f0,'production_qty',None)} "
                f"is_gather={getattr(f0,'is_gather',None)}"
            )
        print(
            f"    guards: keep_farms={TARGET._should_keep_farms_producing()} "
            f"food_short={TARGET._dark_age_food_still_short()} "
            f"cult_w={TARGET._cultivate_missing_wood()//1000} "
            f"wood_reserve={TARGET._plan_expensive_wood_reserve(ignore_age_defer=True)//1000} "
            f"can_afford={TARGET._can_afford_production_cost(f0) if f0 is not None else None} "
            f"spend_past={TARGET._would_spend_past_plan_building((0,60000,0,0), ignore_age_defer=True) if f0 is not None else None} "
            f"recult_ok={TARGET._recultivate_keeps_wood_reserve((0,60000,0,0))}"
        )
        next_mark += MINUTE
        sys.stdout.flush()
