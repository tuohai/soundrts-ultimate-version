# -*- coding: utf-8 -*-
"""jl1 决策探针：找出阻止农田扩张的具体谓词。"""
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
from soundrts.lib.nofloat import PRECISION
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

farm_cost = rules.unit_class("farm").cost

LIMIT = 8 * 60 * 1000
ticks = int(LIMIT / VIRTUAL_TIME_INTERVAL)
next_log = 0
for i in range(ticks):
    world.update()
    t = world.time
    if t >= next_log:
        next_log += 20 * 1000
        farms = sum(1 for u in brit.units if u.type_name == "farm")
        try:
            defer = brit._should_defer_food_building_expansion(farm_cost)
        except Exception as e:
            defer = f"ERR:{e}"
        try:
            spend_past = brit._would_spend_past_plan_building(
                farm_cost, ignore_age_defer=True
            )
        except Exception as e:
            spend_past = f"ERR:{e}"
        try:
            cmw = brit._cultivate_missing_wood() // PRECISION
        except Exception as e:
            cmw = f"ERR:{e}"
        try:
            afwr = brit._age_up_farm_wood_reserve() // PRECISION
        except Exception as e:
            afwr = f"ERR:{e}"
        try:
            thr = brit._resource_low_threshold(2) // PRECISION
        except Exception as e:
            thr = f"ERR:{e}"
        try:
            tgt = brit._target_resource_building_count(2)
        except Exception as e:
            tgt = f"ERR:{e}"
        try:
            below = brit._wood_below_pending_building()
        except Exception as e:
            below = f"ERR:{e}"
        try:
            bfe = brit._before_first_expensive_food_age()
        except Exception as e:
            bfe = f"ERR:{e}"
        try:
            sfe = brit._saving_for_first_expensive_age()
        except Exception as e:
            sfe = f"ERR:{e}"
        try:
            aunf = brit._age_up_needs_food()
        except Exception as e:
            aunf = f"ERR:{e}"
        print(
            f"t={t/1000:5.0f}s farms={farms} food={brit.resources[2]//PRECISION:4d} "
            f"wood={brit.resources[1]//PRECISION:4d} | defer={defer} spendpast={spend_past} "
            f"cmw={cmw} afwr={afwr} thr={thr} tgt={tgt} below={below} "
            f"bfe={bfe} sfe={sfe} aunf={aunf}"
        )
    if "feudal_age" in brit.upgrades:
        break
