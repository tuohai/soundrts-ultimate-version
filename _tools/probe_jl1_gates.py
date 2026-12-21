# -*- coding: utf-8 -*-
"""jl1 probe: print the decision functions that gate farm building."""
from pathlib import Path
import os
import sys

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from soundrts import config

config.mods = "aoe2"

from soundrts.lib.resource import res

res.set_mods("aoe2")
res.load_rules_and_ai()

from soundrts.definitions import VIRTUAL_TIME_INTERVAL, rules
from soundrts.lib.nofloat import PRECISION, to_int
from soundrts.world import World
from soundrts.worldclient import DummyClient
from soundrts.worldplayercomputer import Computer

MAP = ROOT / "mods" / "aoe2" / "multi" / "jl1.txt"

world = World([], 42)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * PRECISION)
world._build_map()

p1 = DummyClient("intermediate")
p1.faction = "britons"
p1.alliance = "1"
p2 = DummyClient("intermediate")
p2.faction = "franks"
p2.alliance = "2"
world.populate_map([p1, p2], random_starts=False, equivalents=True)

comps = [
    p
    for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]
brit = [c for c in comps if c.faction == "britons"][0]

farm_cls = rules.unit_class("farm")
farm_cost = getattr(farm_cls, "cost", (0, to_int("60"), 0, 0))

LIMIT = 8 * 60 * 1000
ticks = int(LIMIT / VIRTUAL_TIME_INTERVAL)
next_log = 0
for i in range(ticks):
    world.update()
    t = world.time
    if t >= next_log:
        next_log += 20 * 1000
        farms = sum(1 for u in brit.units if u.type_name == "farm")
        r = brit.resources
        try:
            reserve = brit._plan_expensive_wood_reserve(ignore_age_defer=True) // PRECISION
        except Exception as e:
            reserve = f"ERR:{e}"
        try:
            spend = brit._would_spend_past_plan_building(farm_cost, ignore_age_defer=True)
        except Exception as e:
            spend = f"ERR:{e}"
        try:
            defer = brit._should_defer_food_building_expansion(farm_cost)
        except Exception as e:
            defer = f"ERR:{e}"
        try:
            farmw = brit._age_up_farm_wood_reserve() // PRECISION
        except Exception as e:
            farmw = f"ERR:{e}"
        try:
            cultivate = brit._cultivate_missing_wood() // PRECISION
        except Exception as e:
            cultivate = f"ERR:{e}"
        try:
            target = brit._target_resource_building_count(2)
        except Exception as e:
            target = f"ERR:{e}"
        try:
            pending = brit._plan_expensive_wood_reserve(ignore_age_defer=True)
        except Exception:
            pending = 0
        print(
            f"t={t/1000:4.0f}s farm={farms} wd={r[1]//PRECISION:4d} f={r[2]//PRECISION:4d} "
            f"reserve={reserve} spendpast={spend} deferfarm={defer} "
            f"farmW={farmw} cultivate={cultivate} target_farms={target} "
            f"keepLumb={brit._keep_lumberjacks()}"
        )
    if "feudal_age" in brit.upgrades:
        break
