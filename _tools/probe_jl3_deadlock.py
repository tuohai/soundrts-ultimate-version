"""jl3: print the exact predicates that decide whether the food engine may spend.

Usage: python _tools/probe_jl3_deadlock.py [minutes]
"""
from __future__ import annotations

import os
import sys
import warnings
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

saved = sys.argv
sys.argv = [saved[0] if saved else "probe"]
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    from soundrts import config
    from soundrts.definitions import VIRTUAL_TIME_INTERVAL, rules
    from soundrts.lib.nofloat import PRECISION as P
    from soundrts.lib.resource import res
    from soundrts.world import World
    from soundrts.worldclient import DummyClient
    from soundrts.worldplayercomputer import Computer
sys.argv = saved

config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()

MAP = ROOT / "mods" / "aoe2" / "multi" / "jl3.txt"
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 12

world = World([], 42)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * P)
world._build_map()

clients = []
for i, fac in enumerate(["britons", "franks", "chinese", "mongols"], start=1):
    c = DummyClient("intermediate")
    c.faction = fac
    c.alliance = str(i)
    clients.append(c)
world.populate_map(clients, random_starts=False, equivalents=True)

comps = [
    p
    for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]

FARM_COST = (0, 60 * P, 0, 0)


def probe(c):
    w = c.resources[1] // P
    out = {
        "wood": w,
        "food": c.resources[2] // P,
        "farms": c.nb("farm"),
        "mills": c.nb("mill"),
        "farm_wood_need": c._farm_engine_wood_need() // P,
        "need_farm_engine_wood": c._need_farm_engine_wood(),
        "cultivate_missing_wood": c._cultivate_missing_wood() // P,
        "food_outranks_wood": c._dark_age_food_outranks_wood(),
        "saving_for_age": c._saving_food_for_age(),
        "plan_next_gold_wood": tuple(x // P for x in
                                     c._plan_next_production_building_cost(
                                         ignore_age_defer=True)),
        "reserve": c._plan_expensive_wood_reserve(ignore_age_defer=True) // P,
        "would_spend_farm": c._would_spend_past_plan_building(
            FARM_COST, ignore_age_defer=True),
        "would_spend_farm_agedefer": c._would_spend_past_plan_building(
            FARM_COST, ignore_age_defer=False),
        "defer_food_expansion": c._should_defer_food_building_expansion(
            FARM_COST),
        "wood_cap": c._wood_gather_worker_cap(len(c._workers)),
        "ratio_food": round(c._resource_need_ratio(2), 2),
        "ratio_wood": round(c._resource_need_ratio(1), 2),
    }
    return out


last = -1
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    minute = int(world.time / 60000)
    if minute == last:
        continue
    last = minute
    if minute not in (2, 4, 6, 8, 10, 12):
        continue
    for c in comps:
        d = probe(c)
        print(f"t={minute:3d}m {c.faction:9s} {d}")
