"""Which component contributes the 175-wood reserve during the feudal save?"""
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


def breakdown(c):
    return {
        "plan_wood_cost": c._plan_wood_building_cost(ignore_age_defer=False) // P,
        "plan_wood_cost_ignore": c._plan_wood_building_cost(ignore_age_defer=True) // P,
        "later_age_startable_wood": c._later_age_startable_production_wood() // P,
        "trainer_wood": c._owned_trainer_wood_need() // P,
        "unlock_wood": c._next_plan_phase_building_wood_need() // P,
        "reserve": c._plan_expensive_wood_reserve(ignore_age_defer=False) // P,
        "reserve_ignore": c._plan_expensive_wood_reserve(ignore_age_defer=True) // P,
        "saving": c._saving_food_for_age(),
        "pending_makers": [
            getattr(m, "__name__", "?")
            for m in c._pending_production_makers(ignore_age_defer=False)
        ],
        "pending_makers_ignore": [
            getattr(m, "__name__", "?")
            for m in c._pending_production_makers(ignore_age_defer=True)
        ],
        "plan_prod_types": list(c._iter_plan_production_type_names()),
        "cur_line_types": list(c._iter_current_get_line_types()),
    }


last = -1
for _ in range(int(13 * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    minute = int(world.time / 60000)
    if minute == last:
        continue
    last = minute
    if minute not in (4, 8, 12):
        continue
    for c in comps:
        print(f"t={minute:3d}m {c.faction:9s} {breakdown(c)}")
    print()
