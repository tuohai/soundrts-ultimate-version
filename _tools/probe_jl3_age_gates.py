# -*- coding: utf-8 -*-
"""jl3: why does the 500-food feudal click not happen?

Franks sits at 388 food.  This probe reports the age-up gates every turn:
is the AI saving for it, how much food it still needs, and whether the
click is blocked.
"""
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
FR = [c for c in comps if c.faction == "franks"][0]


def k(v):
    try:
        return int(v // 1000)
    except Exception:
        return v


last = -1
while world.time < 22 * 60 * 1000:
    world.update()
    if world.time - last < 120 * 1000:
        continue
    last = world.time
    try:
        phases = FR._plan_unmet_phase_names(lookahead=True)
        p = {
            "food": k(FR.resources[2]),
            "wood": k(FR.resources[1]),
            "gold": k(FR.resources[0]),
            "line": getattr(FR, "_line_nb", None),
            "saving_food": FR._saving_food_for_age(),
            "saving_1st": FR._saving_for_first_expensive_age(),
            "before_1st": FR._before_first_expensive_food_age(),
            "age_needs_food": FR._age_up_needs_food(),
            "should_click": FR._should_click_plan_phase(),
            "phases": list(phases)[:2],
            "missing_types": list(FR._age_up_missing_resource_types()),
            "farm_wood_need": k(FR._farm_engine_wood_need()),
            "need_farm_wood": FR._need_farm_engine_wood(),
            "food_outranks": FR._dark_age_food_outranks_wood(),
            "keep_lumb": FR._keep_lumberjacks(),
            "reserve": k(FR._plan_expensive_wood_reserve(ignore_age_defer=True)),
            "low_thr_food": k(FR._resource_low_threshold(2)),
        }
    except Exception as e:
        p = {"EXC": repr(e)}
    print(f"t={world.time // 60000:2d}m {p}")
    sys.stdout.flush()
