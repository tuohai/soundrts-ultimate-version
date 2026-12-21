# -*- coding: utf-8 -*-
"""jl3 (aoe2): full intermediate-AI diagnosis.

Shows per faction: resources, population, worker assignment by target,
farm states (qty / production_mode / cultivate pending), plan line, and
the wood-vs-food balance.
"""
from __future__ import annotations

import logging
import os
import sys
import warnings
from collections import Counter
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
    from soundrts.worldclient import DummyClient
    from soundrts.worldplayercomputer import Computer

sys.argv = saved

MAP = ROOT / "mods" / "aoe2" / "multi" / "jl3.txt"

world = World([], 42)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * PRECISION)
world._build_map()
clients = []
for i, fac in enumerate(["britons", "franks", "chinese", "mongols"]):
    c = DummyClient("intermediate")
    c.faction = fac
    c.alliance = str(i + 1)
    clients.append(c)
world.populate_map(clients, random_starts=False, equivalents=True)

comps = [
    p
    for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]

last = -1
while world.time < 22 * 60 * 1000:
    world.update()
    if world.time - last < 60 * 1000:
        continue
    last = world.time
    print(f"===== t={world.time // 60000}m =====")
    for c in comps:
        rs = c.resources
        workers = list(getattr(c, "_workers", ()) or ())
        assign = Counter()
        for u in workers:
            orders = getattr(u, "orders", None) or ()
            o = orders[0] if orders else None
            kw = getattr(o, "keyword", None) if o else None
            if kw != "gather":
                assign[kw or "idle"] += 1
                continue
            tgt = getattr(o, "target", None)
            tn = getattr(tgt, "type_name", "?")
            rt = getattr(tgt, "resource_type", None)
            assign[f"{tn}/{rt}"] += 1
        farms = [u for u in c.units if getattr(u, "auto_cultivate", 0)]
        fdesc = []
        for f in farms:
            pm = getattr(f, "current_production_mode", None)
            fdesc.append(
                f"{getattr(f, 'resource_qty', 0)}{'*' if pm else ''}"
                f"@{f.place.x // PRECISION},{f.place.y // PRECISION}"
            )
        other = Counter(
            getattr(u, "type_name", "?")
            for u in c.units
            if not getattr(u, "auto_cultivate", 0)
            and "villager" not in getattr(u, "type_name", "")
            and not getattr(u, "type_name", "").endswith("_villager")
            and getattr(u, "type_name", "") not in ("villager",)
            and "herdsman" not in getattr(u, "type_name", "")
        )
        print(
            f"  {c.faction:8s} g={rs[0] // 1000:4d} w={rs[1] // 1000:4d} "
            f"f={rs[2] // 1000:4d} s={rs[3] // 1000:3d} | "
            f"wkr={len(workers):2d} line={getattr(c, '_line_nb', '?'):2d} "
            f"up={list(getattr(c, 'upgrades', ()) or ())}"
        )
        print(f"      farms: {fdesc}")
        print(f"      assign: {dict(assign)}")
        print(f"      built: {dict(other)}")
    print()
