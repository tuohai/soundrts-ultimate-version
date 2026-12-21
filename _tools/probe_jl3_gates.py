# -*- coding: utf-8 -*-
"""jl3 gates probe: economy decision functions for every AI."""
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
from soundrts.worldunit import Soldier

MAP = ROOT / "mods" / "aoe2" / "multi" / "jl3.txt"

world = World([], 42)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * PRECISION)
world._build_map()

clients = []
for i, faction in enumerate(("britons", "franks", "mongols")):
    c = DummyClient("intermediate")
    c.faction = faction
    c.alliance = str(i + 1)
    clients.append(c)
world.populate_map(clients, random_starts=False, equivalents=True)

comps = [
    p
    for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]

farm_cls = rules.unit_class("farm")
farm_cost = getattr(farm_cls, "cost", (0, to_int("60"), 0, 0))

LIMIT = int(sys.argv[1]) * 60 * 1000 if len(sys.argv) > 1 else 20 * 60 * 1000
ticks = int(LIMIT / VIRTUAL_TIME_INTERVAL)
next_log = 0
for i in range(ticks):
    world.update()
    t = world.time
    if t >= next_log:
        next_log += 60 * 1000
        for c in comps:
            r = c.resources
            farms = sum(1 for u in c.units if u.type_name == "farm")
            army = sum(1 for u in c.units if isinstance(u, Soldier))
            def safe(fn, div=False):
                try:
                    v = fn()
                    if div and isinstance(v, int):
                        return v // PRECISION
                    return v
                except Exception:
                    return "ERR"
            print(
                f"t={t/1000:5.0f}s {c.faction:9s} farm={farms} army={army:2d} "
                f"wd={r[1]//PRECISION:4d} f={r[2]//PRECISION:4d} "
                f"reserve={safe(lambda: c._plan_expensive_wood_reserve(ignore_age_defer=True), True)} "
                f"spendpast={safe(lambda: c._would_spend_past_plan_building(farm_cost, ignore_age_defer=True))} "
                f"deferfarm={safe(lambda: c._should_defer_food_building_expansion(farm_cost))} "
                f"tfarm={safe(lambda: c._target_resource_building_count(2))} "
                f"keepL={safe(lambda: c._keep_lumberjacks())} "
                f"lowthrF={safe(lambda: c._resource_low_threshold(2), True)} "
                f"line={getattr(c, '_line_nb', '?')}"
            )
        print()
