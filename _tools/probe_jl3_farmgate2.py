# -*- coding: utf-8 -*-
"""jl3: which gate blocks the *second* farm?

The first probe showed the wood freeze (wood stuck at 40 from 3m30s to
18m30s).  This one asks the next question: even when the AI *has* the
60 wood a farm costs, is the farm actually built?  Every gate that can
veto a farm build is printed side by side.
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
    from soundrts.definitions import rules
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


def fmt(ms):
    s = ms / 1000.0
    return f"{int(s // 60)}m{s % 60:04.1f}s"


def farm_count(c):
    n = 0
    for u in getattr(c, "units", ()) or ():
        if getattr(u, "auto_cultivate", 0):
            n += 1
    return n


last = -1
while world.time < 10 * 60 * 1000:
    world.update()
    if world.time - last < 60 * 1000:
        continue
    last = world.time
    c = comps[0]
    res_list = list(getattr(c, "resources", []) or [])
    food = res_list[2] if len(res_list) > 2 else 0
    wood = res_list[1] if len(res_list) > 1 else 0

    farm_types = c._resource_building_types("resource3")
    farm_cls = rules.unit_class(farm_types[0]) if farm_types else None
    farm_cost = tuple(getattr(farm_cls, "cost", ()) or ()) if farm_cls else ()

    print(f"=== t={fmt(world.time)} wood={int(wood/1000)} food={int(food/1000)}")
    print(
        f"    farms={farm_count(c)} target={c._target_resource_building_count(2)}"
        f" farm_cost={farm_cost} missing={c.missing_resources(farm_cost)}"
    )
    print(
        "    pending_makers="
        + str(
            [
                getattr(mc, "type_name", None) or getattr(mc, "__name__", None)
                for mc in c._pending_production_makers(ignore_age_defer=True)
            ]
        )
    )
    for name, args in (
        ("_plan_next_production_building_cost", (True,)),
        ("_plan_wood_building_cost", (True,)),
        ("_next_plan_phase_building_wood_need", ()),
        ("_has_startable_plan_production_building", ()),
        ("_age_click_in_progress", ()),
        ("_age_up_needs_food", ()),
        ("_saving_for_first_expensive_age", ()),
        ("_saving_food_for_age", ()),
        ("_cultivate_missing_wood", ()),
        ("_should_defer_food_building_expansion", (farm_cost,)),
        ("_would_spend_past_plan_building", (farm_cost, True)),
        ("_wood_almost_covers_plan_building", ()),
        ("_can_afford_production_cost", ()),
    ):
        try:
            val = getattr(c, name)(*args)
        except Exception as exc:
            val = f"ERR {exc!r}"
        print(f"    {name}{args} = {val}")
    sys.stdout.flush()
