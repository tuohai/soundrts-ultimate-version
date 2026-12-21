# -*- coding: utf-8 -*-
"""Probe jl1 dark age: why are so few farms built?  Dump the decision gates."""
import os
import sys
from pathlib import Path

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
from soundrts.worldunit import BuildingSite

MAP = ROOT / "mods" / "aoe2" / "multi" / "jl1.txt"


def _type_names(player):
    names = []
    for u in list(getattr(player, "units", []) or []):
        if isinstance(u, BuildingSite):
            t = getattr(u, "type", None)
            names.append(
                getattr(t, "__name__", None) or getattr(t, "type_name", None) or "site"
            )
        else:
            names.append(getattr(u, "type_name", "?"))
    return names


def _safe(fn, *a):
    try:
        return fn(*a)
    except Exception as e:
        return f"ERR:{e}"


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

game_limit_ms = 12 * 60 * 1000
ticks = int(game_limit_ms / VIRTUAL_TIME_INTERVAL)
next_report = 0
for _ in range(ticks):
    world.update()
    if world.time >= next_report:
        next_report += 30 * 1000
        for ci, c in enumerate(comps):
            names = _type_names(c)
            farms = sum(1 for n in names if n == "farm")
            food = c.resources[2] // PRECISION if len(c.resources) > 2 else 0
            wood = c.resources[1] // PRECISION if len(c.resources) > 1 else 0
            print(
                f"t={world.time/1000:7.1f}s ai{ci} {c.faction:8s} farms={farms} "
                f"food={food:4d} wood={wood:4d} "
                f"reserve={_safe(c._plan_expensive_wood_reserve, True)!s:>8} "
                f"farmres={_safe(c._age_up_farm_wood_reserve)!s:>8} "
                f"cultw={_safe(c._cultivate_missing_wood)!s:>8} "
                f"deferFarm={_safe(c._should_defer_food_building_expansion)!s:>6} "
                f"keepLJ={_safe(c._keep_lumberjacks)!s:>6} "
                f"darkFood={_safe(c._dark_age_food_outranks_wood)!s:>6} "
                f"needWoodFarms={_safe(c._need_wood_for_age_up_farms)!s:>6} "
                f"belowPend={_safe(c._wood_below_pending_building)!s:>6}",
                flush=True,
            )
