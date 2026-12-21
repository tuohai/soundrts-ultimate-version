# -*- coding: utf-8 -*-
"""jl3: what is each farm actually doing?

The food-rate trace shows the AI harvesting only ~10-30 food per 30 s with
6 villagers on the fields, and ``_cultivate_missing_wood()`` returning 0
even though the farm must be empty (the whole 175 food was harvested by
3m30s).  ``_cultivate_missing_wood`` skips farms that are ``is_producing``
or that carry orders — so a farm stuck in either state is invisible to the
wood logic *and* contributes no food.

This probe dumps the per-farm state so the real blocker is visible.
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


def farm_states(c):
    out = []
    for u in getattr(c, "units", ()) or ():
        if not getattr(u, "auto_cultivate", 0):
            continue
        orders = getattr(u, "orders", None) or ()
        out.append(
            "qty={:<6} prod={:<5} mode={:<6} orders={}".format(
                # NB: farm.resource_qty is RAW (175), not PRECISION-scaled.
                getattr(u, "resource_qty", 0),
                str(getattr(u, "is_producing", False)),
                str(getattr(u, "current_production_mode", None)),
                [getattr(o, "keyword", "?") for o in orders] or "-",
            )
        )
    return out


last = -1
while world.time < 14 * 60 * 1000:
    world.update()
    if world.time - last < 60 * 1000:
        continue
    last = world.time
    c = comps[0]
    res_list = list(getattr(c, "resources", []) or [])
    food = res_list[2] if len(res_list) > 2 else 0
    wood = res_list[1] if len(res_list) > 1 else 0
    print(f"=== t={fmt(world.time)} wood={int(wood/1000)} food={int(food/1000)}")
    for s in farm_states(c):
        print(f"    farm {s}")
    print(f"    cultivate_missing_wood={c._cultivate_missing_wood()}")
    print(f"    has_harvestable={c._has_harvestable_food_buildings()}")
    sys.stdout.flush()
