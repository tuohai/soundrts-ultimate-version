# -*- coding: utf-8 -*-
"""jl3: dump the AI's economy predicates every 30 s."""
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
TARGET = comps[0]


def fmt(ms):
    s = ms / 1000.0
    return f"{int(s // 60)}m{s % 60:04.1f}s"


def k(v):
    return int(v / 1000) if isinstance(v, (int, float)) else v


last = -1
while world.time < 22 * 60 * 1000:
    world.update()
    if world.time - last < 60 * 1000:
        continue
    last = world.time
    c = TARGET
    res_list = list(getattr(c, "resources", []) or [])
    wood = res_list[1] if len(res_list) > 1 else 0
    food = res_list[2] if len(res_list) > 2 else 0
    farms = [
        u
        for u in (getattr(c, "units", ()) or ())
        if getattr(u, "auto_cultivate", 0)
    ]
    try:
        p = {
            "workers": len(getattr(c, "_workers", ()) or ()),
            "keep_lumb": c._keep_lumberjacks(),
            "food_outranks_wood": c._dark_age_food_outranks_wood(),
            "need_farm_wood": c._need_farm_engine_wood(),
            "farm_wood_need": k(c._farm_engine_wood_need()),
            "need_wood_age_farms": c._need_wood_for_age_up_farms(),
            "wood_below_pending": c._wood_below_pending_building(),
            "reserve": k(c._plan_expensive_wood_reserve(ignore_age_defer=True)),
            "saving_food": c._saving_food_for_age(),
            "saving_1st": c._saving_for_first_expensive_age(),
            "before_1st": c._before_first_expensive_food_age(),
            "age_needs_food": c._age_up_needs_food(),
            "ratio_food": c._resource_need_ratio(2),
            "ratio_wood": c._resource_need_ratio(1),
            "cult_missing": k(c._cultivate_missing_wood()),
            "wood_cap": c._wood_gather_worker_cap(len(getattr(c, "_workers", ()) or ())),
        }
    except Exception as exc:
        p = {"EXC": repr(exc)}
    print(
        f"=== t={fmt(world.time)} wood={k(wood)} food={k(food)} farms={len(farms)}"
    )
    for kk, vv in p.items():
        print(f"      {kk} = {vv}")
    sys.stdout.flush()
