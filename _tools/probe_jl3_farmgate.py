# -*- coding: utf-8 -*-
"""jl3: why does AI0 build only ONE farm while it holds 215 wood?"""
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
LOG = []

_orig_ensure = Computer._ensure_resource_buildings


def _patched_ensure(self, missing_indices):
    if self is TARGET and world.time < 12 * 60 * 1000:
        res_list = list(getattr(self, "resources", []) or [])
        wood = res_list[1] if len(res_list) > 1 else 0
        food = res_list[2] if len(res_list) > 2 else 0
        target = self._target_resource_building_count(2)
        farm_types = self._resource_building_types("resource3")
        owned = sum(self.future_nb([n]) for n in farm_types)
        LOG.append(
            "  [ensure] missing=%s wood=%d food=%d target_farms=%d owned=%d "
            "unlock_w=%s reserve=%s defer=%s past_plan=%s plan_cost=%s"
            % (
                missing_indices,
                wood // 1000,
                food // 1000,
                target,
                owned,
                self._next_plan_phase_building_wood_need() // 1000,
                self._plan_expensive_wood_reserve(ignore_age_defer=True) // 1000,
                self._should_defer_food_building_expansion((0, 60000, 0, 0)),
                self._would_spend_past_plan_building((0, 60000, 0, 0), ignore_age_defer=True),
                self._plan_next_production_building_cost(ignore_age_defer=True),
            )
        )
    return _orig_ensure(self, missing_indices)


Computer._ensure_resource_buildings = _patched_ensure


def fmt(ms):
    s = ms / 1000.0
    return f"{int(s // 60)}m{s % 60:04.1f}s"


last = -1
while world.time < 12 * 60 * 1000:
    world.update()
    if world.time - last < 60 * 1000:
        continue
    last = world.time
    res_list = list(getattr(TARGET, "resources", []) or [])
    wood = res_list[1] if len(res_list) > 1 else 0
    food = res_list[2] if len(res_list) > 2 else 0
    farms = [
        u
        for u in (getattr(TARGET, "units", ()) or ())
        if getattr(u, "auto_cultivate", 0)
    ]
    print(
        f"=== t={fmt(world.time)} wood={int(wood/1000)} food={int(food/1000)} "
        f"farms={len(farms)} qty={[getattr(f,'resource_qty',0) for f in farms]}"
    )
    for line in LOG[-3:]:
        print(line)
    LOG.clear()
    sys.stdout.flush()
