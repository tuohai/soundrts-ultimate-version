# -*- coding: utf-8 -*-
"""jl3: what is the food engine actually doing? Farms, villagers, gates.

Prints, per AI and per minute:
  * every farm: resource_qty (display units), production mode, is_producing
  * the villagers: which resource they gather
  * the AI's own gating predicates that decide whether food may win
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

MINUTE = 60 * 1000
next_mark = 2 * MINUTE
prev_food = {c: 0 for c in comps}

while world.time < 20 * MINUTE:
    world.update()
    if world.time < next_mark:
        continue
    m = next_mark // MINUTE
    next_mark += MINUTE
    for c in comps:
        r = list(getattr(c, "resources", []) or [])
        food = r[2] // 1000 if len(r) > 2 else 0
        wood = r[1] // 1000 if len(r) > 1 else 0
        farms = [
            u
            for u in getattr(c, "units", []) or []
            if getattr(u, "type_name", None) == "farm"
        ]
        fq = ",".join(
            f"{int(getattr(f, 'resource_qty', 0) or 0)}"
            f"{'A' if getattr(f, 'current_production_mode', None) == 'auto' else '-'}"
            f"{'p' if getattr(f, 'is_producing', False) else '-'}"
            for f in farms
        )
        nf = sum(
            1
            for u in getattr(c, "_workers", ()) or ()
            if u.orders
            and u.orders[0].keyword == "gather"
            and c._target_resource_index(u.orders[0].target) == 2
        )
        nw = sum(
            1
            for u in getattr(c, "_workers", ()) or ()
            if u.orders
            and u.orders[0].keyword == "gather"
            and c._target_resource_index(u.orders[0].target) == 1
        )
        gates = []
        for name in (
            "_saving_food_for_age",
            "_dark_age_food_outranks_wood",
            "_need_farm_engine_wood",
            "_keep_lumberjacks",
            "_cultivate_missing_wood",
            "_before_first_expensive_food_age",
            "_age_up_needs_food",
        ):
            try:
                gates.append(f"{name[1:]}={getattr(c, name)()}")
            except Exception as exc:  # pragma: no cover - diagnostic only
                gates.append(f"{name[1:]}=ERR({exc})")
        print(
            f"{m:2d}m {c.faction:8s} f={food:4d}({food - prev_food[c]:+d}) w={wood:3d} "
            f"vils={len(getattr(c, '_workers', ()) or ())} "
            f"foodhands={nf} woodhands={nw} farms=[{fq}]"
        )
        print(f"      {' '.join(gates)}")
        prev_food[c] = food
    sys.stdout.flush()
