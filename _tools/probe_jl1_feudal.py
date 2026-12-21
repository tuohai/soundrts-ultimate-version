# -*- coding: utf-8 -*-
"""jl1 (aoe2): why is feudal not detected / not reached?"""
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
    from soundrts.worldclient import DummyClient
    from soundrts.worldplayercomputer import Computer

sys.argv = saved

MAP = ROOT / "mods" / "aoe2" / "multi" / "jl1.txt"

world = World([], 42)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * PRECISION)
world._build_map()
clients = []
for i, fac in enumerate(["britons", "franks"]):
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
print("comps:", [(c.faction, c.client.faction) for c in comps])

prev_food = {id(c): None for c in comps}
last = -1
while world.time < 14 * 60 * 1000:
    world.update()
    for c in comps:
        f = c.resources[2] // 1000
        p = prev_food[id(c)]
        if p is not None and f < p - 5:
            print(
                f"t={world.time // 1000}s {c.faction}: food {p} -> {f} "
                f"(spent {p - f})  line={getattr(c, '_line_nb', '?')} "
                f"upgrades={list(getattr(c, 'upgrades', ()) or ())}"
            )
        prev_food[id(c)] = f
    if world.time - last < 30 * 1000:
        continue
    last = world.time
    for c in comps:
        adv = []
        for u in c.units:
            for o in getattr(u, "orders", ()) or ():
                kw = getattr(o, "keyword", None)
                if kw in ("advance", "research"):
                    t = getattr(o, "type", None)
                    adv.append(
                        (
                            kw,
                            getattr(t, "__name__", None) or getattr(t, "type_name", None),
                            o.cost if hasattr(o, "cost") else None,
                        )
                    )
        print(
            f"t={world.time // 1000}s {c.faction}: f={c.resources[2] // 1000} "
            f"w={c.resources[1] // 1000} line={getattr(c, '_line_nb', '?')} "
            f"upgrades={list(getattr(c, 'upgrades', ()) or ())} orders={adv}"
        )
