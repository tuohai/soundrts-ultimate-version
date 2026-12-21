# -*- coding: utf-8 -*-
"""jl3: exact values inside the farm / wood bookkeeping."""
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


def fmt(ms):
    s = ms / 1000.0
    return f"{int(s // 60)}m{s % 60:04.1f}s"


last = -1
while world.time < 8 * 60 * 1000:
    world.update()
    if world.time - last >= 60 * 1000:
        last = world.time
        c = comps[0]
        res_list = list(getattr(c, "resources", []) or [])
        wood = res_list[1] if len(res_list) > 1 else 0
        print(f"=== t={fmt(world.time)} wood={int(wood/1000)}")
        for u in list(getattr(c, "units", ()) or ()):
            tn = getattr(u, "type_name", "?")
            if tn not in ("farm", "pasture", "mill", "frank_mill"):
                continue
            print(
                f"    {tn:10s} auto_cult={getattr(u,'auto_cultivate',None)!r} "
                f"is_producing={getattr(u,'is_producing','<MISS>')!r} "
                f"orders={[getattr(o,'keyword','?') for o in (getattr(u,'orders',None) or [])]} "
                f"qty={getattr(u,'resource_qty','<MISS>')!r} "
                f"prod_mode={getattr(u,'current_production_mode','<MISS>')!r} "
                f"prod_cost={getattr(u,'production_cost','<MISS>')!r}"
            )
        print(f"    _cultivate_missing_wood = {c._cultivate_missing_wood()}")
        print(f"    _can_afford(farm) = ", end="")
        for u in c.units:
            if getattr(u, "type_name", "") == "farm":
                print(c._can_afford_production_cost(u), end=" ")
        print()
        print(f"    _keep_lumberjacks={c._keep_lumberjacks()} "
              f"_dark_food_outranks_wood={c._dark_age_food_outranks_wood()} "
              f"_wood_cap={c._wood_gather_worker_cap(len(list(getattr(c,'_workers',()) or ())))} "
              f"_need_ratio_wood={c._resource_need_ratio(1):.2f} "
              f"_need_ratio_food={c._resource_need_ratio(2):.2f}")
        sys.stdout.flush()
