# -*- coding: utf-8 -*-
"""jl3: dump AI0 decision predicates every 15s."""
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


def safe(fn, default="?"):
    try:
        v = fn()
    except Exception as e:
        return f"ERR({type(e).__name__})"
    return v


last = -1
while world.time < 14 * 60 * 1000:
    world.update()
    if world.time - last < 30 * 1000:
        continue
    last = world.time
    c = TARGET
    r = list(getattr(c, "resources", []) or [])
    wood = r[1] // 1000 if len(r) > 1 else 0
    food = r[2] // 1000 if len(r) > 2 else 0
    n_w = len(getattr(c, "_workers", ()) or ())
    on_wood = safe(lambda: c._count_gatherers_for_resource(1))
    on_food = safe(lambda: c._count_gatherers_for_resource(2))
    print(
        f"=== t={fmt(world.time)} wood={wood} food={food} vils={n_w} "
        f"on_wood={on_wood} on_food={on_food}"
    )
    for name in (
        "_before_first_expensive_food_age",
        "_age_up_needs_food",
        "_saving_for_first_expensive_age",
        "_keep_lumberjacks",
        "_need_farm_engine_wood",
        "_farm_engine_needs_wood",
        "_wood_below_pending_building",
        "_need_wood_for_age_up_farms",
        "_dark_age_food_still_short",
        "_should_keep_farms_producing",
        "_should_click_plan_phase",
        "_saving_food_for_age",
    ):
        print(f"    {name} = {safe(lambda n=name: getattr(c, n)())}")
    print(f"    wood_cap = {safe(lambda: c._wood_gather_worker_cap(n_w))}")
    print(f"    expensive_reserve = {safe(lambda: c._plan_expensive_wood_reserve(ignore_age_defer=True))}")
    print(f"    farm_wood_need = {safe(lambda: c._farm_engine_wood_need())}")
    print(f"    cultivate_missing_wood = {safe(lambda: c._cultivate_missing_wood())}")
    print(f"    target_farms = {safe(lambda: c._target_resource_building_count(2))}")
    print(f"    unmet_phases = {safe(lambda: c._plan_unmet_phase_names(lookahead=True))}")
    print(f"    phase_cost = {safe(lambda: getattr(c.resources, '__len__', lambda: 0)())}")
    sys.stdout.flush()
