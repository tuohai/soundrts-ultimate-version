# -*- coding: utf-8 -*-
"""Trace the jl3 wood/farm deadlock on the franks AI."""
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


farm_cls = rules.unit_class("farm")
last = -1
while world.time < 10 * 60 * 1000:
    world.update()
    if world.time - last >= 60 * 1000:
        last = world.time
        c = comps[0]
        res = list(getattr(c, "resources", []) or [])
        wood = res[1] if len(res) > 1 else 0
        farms = [u for u in c.units if getattr(u, "type_name", "") == "farm"]
        print(
            f"t={fmt(world.time):8s} wood={int(wood/1000):4d} "
            f"farms={len(farms)} "
            f"cult_missing_wood={int(c._cultivate_missing_wood()/1000)} "
            f"age_up_farm_reserve={int(c._age_up_farm_wood_reserve()/1000)} "
            f"need_wood_for_farms={c._need_wood_for_age_up_farms()} "
            f"keep_lj={c._keep_lumberjacks()} "
            f"wood_below_pending={c._wood_below_pending_building()} "
            f"reserve={int(c._plan_expensive_wood_reserve(ignore_age_defer=True)/1000)} "
            f"dark_food_outranks_wood={c._dark_age_food_outranks_wood()} "
            f"food_short={c._dark_age_food_still_short()}"
        )
        for u in farms:
            print(
                f"      farm producing={getattr(u,'is_producing',None)} "
                f"qty={int(getattr(u,'resource_qty',0)/1000)} "
                f"orders={[getattr(o,'keyword','?') for o in (getattr(u,'orders',None) or [])]} "
                f"auto_cultivate={getattr(u,'auto_cultivate',None)} "
                f"mode={getattr(u,'current_production_mode',None)}"
            )
        sys.stdout.flush()
