# -*- coding: utf-8 -*-
"""jl3: what is every worker doing, and what food source do they pick?

The gate probe showed only ~3 of 7 workers carrying a gather order while
the food stockpile grew at ~40/min.  AoE2 needs ~19 food/min per farmer on
a farm (gather_rate farm 0.32), so a full food engine should reach 500
food in ~5-6 minutes.  This probe shows each worker's order and which
food source it is harvesting (the farm vs the wild orchard), so the
bottleneck is visible.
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


def describe(c):
    lines = []
    for u in getattr(c, "_workers", ()) or ():
        orders = getattr(u, "orders", None) or ()
        if not orders:
            lines.append("idle")
            continue
        o = orders[0]
        kw = getattr(o, "keyword", "?")
        tgt = getattr(o, "target", None)
        tn = getattr(tgt, "type_name", None) or getattr(tgt, "resource_type", None)
        lines.append(f"{kw}:{tn}")
    return lines


last = -1
while world.time < 16 * 60 * 1000:
    world.update()
    if world.time - last < 60 * 1000:
        continue
    last = world.time
    c = comps[0]
    res_list = list(getattr(c, "resources", []) or [])
    food = res_list[2] if len(res_list) > 2 else 0
    wood = res_list[1] if len(res_list) > 1 else 0
    farms = [
        u for u in (getattr(c, "units", ()) or ()) if getattr(u, "auto_cultivate", 0)
    ]
    print(f"=== t={fmt(world.time)} wood={int(wood/1000)} food={int(food/1000)} "
          f"farms={len(farms)}")
    counts = {}
    for d in describe(c):
        counts[d] = counts.get(d, 0) + 1
    print(f"    workers={sorted(counts.items())}")
    print(
        f"    farm_qty={[getattr(f,'resource_qty',0) for f in farms]}"
        f" wood_cap={c._wood_gather_worker_cap(len(c._workers))}"
        f" keep_lj={c._keep_lumberjacks()}"
        f" need_engine={c._need_farm_engine_wood()}"
    )
    sys.stdout.flush()
