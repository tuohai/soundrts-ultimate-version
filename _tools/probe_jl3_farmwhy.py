# -*- coding: utf-8 -*-
"""Why does the franks AI build only one farm on jl3?"""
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
    from soundrts.definitions import rules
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


def fmt(ms):
    s = ms / 1000.0
    return f"{int(s // 60)}m{s % 60:04.1f}s"


last = -1
while world.time < 12 * 60 * 1000:
    world.update()
    if world.time - last >= 180 * 1000:
        last = world.time
        print(f"--- t={fmt(world.time)} ---")
        for c in comps:
            farms = [
                u for u in c.units if getattr(u, "type_name", "") in ("farm", "pasture")
            ]
            n_farm = len(farms)
            target = c._target_resource_building_count(2)
            res = list(getattr(c, "resources", []) or [])
            wood = res[1] if len(res) > 1 else 0
            food = res[2] if len(res) > 2 else 0
            farm_cls = rules.unit_class("farm")
            missing = c.missing_resources(farm_cls.cost)
            past = c._would_spend_past_plan_building(farm_cls.cost, ignore_age_defer=True)
            defer = c._should_defer_food_building_expansion(farm_cls.cost)
            lock = c._warehouse_spend_blocked_by_wood_reserve(farm_cls.cost)
            thr = c._resource_low_threshold(2)
            prod = [getattr(u, "type_name", "?") for u in c.units if getattr(u, "is_a_building", False)]
            print(
                f"  {c.faction:8s} farms={n_farm}/{target} food={int(food/1000)} "
                f"wood={int(wood/1000)} thr={int(thr/1000)} "
                f"missing={missing} past_plan={past} defer_food={defer} "
                f"wh_block={lock} future_nb_farm={c.future_nb(['farm'])} "
                f"low_thr={food < thr} types={prod}"
            )
            sys.stdout.flush()
