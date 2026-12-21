# -*- coding: utf-8 -*-
"""jl3: per-minute economy snapshot for every intermediate AI."""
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
next_mark = MINUTE
while world.time < 16 * MINUTE:
    world.update()
    if world.time >= next_mark:
        m = next_mark // MINUTE
        print(f"=== {m}m ===")
        for c in comps:
            r = list(getattr(c, "resources", []) or [])
            food = r[2] // 1000 if len(r) > 2 else 0
            wood = r[1] // 1000 if len(r) > 1 else 0
            farms = c.future_nb(["farm"]) if hasattr(c, "future_nb") else 0
            by_idx = {}
            for u in getattr(c, "_workers", ()) or ():
                orders = getattr(u, "orders", None) or ()
                o = orders[0] if orders else None
                kw = getattr(o, "keyword", None)
                idx = c._target_resource_index(getattr(o, "target", None))
                key = f"{kw}:{idx}"
                by_idx[key] = by_idx.get(key, 0) + 1
            ups = [u for u in (getattr(c, "upgrades", None) or []) if "age" in u]
            print(
                f"  {c.faction:9s} food={food:4d} wood={wood:4d} farms={farms} "
                f"vils={len(getattr(c, '_workers', ()) or ())} ages={ups} {by_idx}"
            )
            print(
                f"            keep_lj={c._keep_lumberjacks()} "
                f"need_farmw={c._need_farm_engine_wood()} "
                f"farm_need={c._farm_engine_wood_need()//1000} "
                f"saving_food={c._saving_food_for_age()} "
                f"dark_food>wood={c._dark_age_food_outranks_wood()} "
                f"age_needs_food={c._age_up_needs_food()}"
            )
        sys.stdout.flush()
        next_mark += MINUTE
