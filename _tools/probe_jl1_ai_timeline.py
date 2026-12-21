# -*- coding: utf-8 -*-
"""jl1 诊断：中级 AI 的资源/建筑/科技时间线。"""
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
print("comps:", len(comps))

LIMIT = 14 * 60 * 1000
ticks = int(LIMIT / VIRTUAL_TIME_INTERVAL)
last = -1
for i in range(ticks):
    world.update()
    t = world.time
    minute = t // 60000
    if minute != last and minute % 2 == 0:
        last = minute
        for c in comps:
            res_ = c.resources
            names = [u.type_name for u in c.units]
            buildings = sorted({n for n in names if "site" not in n})
            workers = sum(1 for u in c.units if getattr(u, "is_a_worker", False))
            print(
                f"t={t//1000:5d}s {c.faction:9s} res="
                f"{res_[0]//PRECISION:4d}/{res_[1]//PRECISION:4d}/{res_[2]//PRECISION:4d} "
                f"workers={workers:2d} up={list(c.upgrades)} "
                f"bld={buildings[:14]}"
            )
    if all("feudal_age" in c.upgrades for c in comps):
        print(f"ALL FEUDAL at {t//1000}s")
        break

print()
for c in comps:
    print(c.faction, "upgrades:", list(c.upgrades))
    print("  plan:", getattr(c, "_plan", None))
    print(
        "  unmet phases:",
        c._plan_unmet_phase_names(lookahead=True),
        "saving_food:",
        c._saving_food_for_age(),
        "before_first:",
        c._before_first_expensive_food_age(),
    )
    print("  food low threshold:", c._resource_low_threshold(2) // PRECISION)
    print("  drop off:", c._choose_food_drop_off() if hasattr(c, "_choose_food_drop_off") else "?")
