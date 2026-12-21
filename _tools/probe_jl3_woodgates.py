# -*- coding: utf-8 -*-
"""jl3: dump the exact decision values during the dark-age wood freeze.

Why this exists
---------------
On jl3 the intermediate franks AI freezes its wood at 40 from ~3m30s to
~18m30s.  A farm costs 60 wood, so no second farm can be planted, and the
500-food feudal click slips to 17m30s (completed 19m30s).  With no soldiers
the AI never attacks.

This probe prints every gate that decides "may a worker go chop wood?" so
the fix targets the real blocker instead of a guessed one.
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


def fmt(ms):
    s = ms / 1000.0
    return f"{int(s // 60)}m{s % 60:04.1f}s"


def farms(c):
    n = 0
    for u in getattr(c, "units", ()) or ():
        if getattr(u, "auto_cultivate", 0):
            n += 1
    return n


def workers_on(c, idx):
    n = 0
    for u in getattr(c, "_workers", ()) or ():
        orders = getattr(u, "orders", None) or ()
        if not orders:
            continue
        if getattr(orders[0], "keyword", None) != "gather":
            continue
        if c._target_resource_index(orders[0].target) == idx:
            n += 1
    return n


last = -1
while world.time < 12 * 60 * 1000:
    world.update()
    if world.time - last < 60 * 1000:
        continue
    last = world.time
    c = comps[0]
    res_list = list(getattr(c, "resources", []) or [])
    food = res_list[2] if len(res_list) > 2 else 0
    wood = res_list[1] if len(res_list) > 1 else 0
    print(f"=== t={fmt(world.time)} wood={int(wood/1000)} food={int(food/1000)}")
    print(
        f"    farms={farms(c)} target_farms={c._target_resource_building_count(2)}"
        f" types={c._resource_building_types('resource3')}"
    )
    print(
        f"    wood_workers={workers_on(c, 1)} food_workers={workers_on(c, 2)}"
        f" n_workers={len(getattr(c, '_workers', ()) or ())}"
    )
    for name in (
        "_saving_food_for_age",
        "_age_up_needs_food",
        "_keep_lumberjacks",
        "_dark_age_food_outranks_wood",
        "_need_wood_for_age_up_farms",
        "_wood_below_pending_building",
        "_has_harvestable_food_buildings",
        "_before_first_expensive_food_age",
        "_saving_for_first_expensive_age",
    ):
        try:
            val = getattr(c, name)()
        except Exception as exc:
            val = f"ERR {exc!r}"
        print(f"    {name} = {val}")
    for name, args in (
        ("_cultivate_missing_wood", ()),
        ("_age_up_farm_wood_reserve", ()),
        ("_plan_expensive_wood_reserve", (True,)),
        ("_resource_need_ratio", (1,)),
        ("_resource_need_ratio", (2,)),
    ):
        try:
            val = getattr(c, name)(*args)
        except Exception as exc:
            val = f"ERR {exc!r}"
        print(f"    {name}{args} = {val}")
    sys.stdout.flush()
