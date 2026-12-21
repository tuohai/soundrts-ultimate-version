# -*- coding: utf-8 -*-
"""jl3: the food worker's cycle — why is the food rate 3x too low?

Theory: a farm worker harvests 10 food at 0.32/s = 31 s, walks ~0 squares
(the mill sits on the town center's square) -> ~18 food/min per worker.
With 4 workers that is 70 food/min, and 500 food would take 7 minutes.

Reality on jl3: ~20 food/min total.  So the food workers are idle most of
the time.  This probe reports their gather-mode distribution.
"""
from __future__ import annotations

import logging
import os
import sys
import warnings
from collections import Counter, defaultdict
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

food_modes = defaultdict(Counter)
wood_modes = defaultdict(Counter)
order_kw = defaultdict(Counter)
farm_stock = defaultdict(list)
last = -1
while world.time < 12 * 60 * 1000:
    world.update()
    for c in comps:
        for u in getattr(c, "_workers", ()) or ():
            orders = getattr(u, "orders", None) or ()
            o = orders[0] if orders else None
            kw = getattr(o, "keyword", None) if o else None
            order_kw[c.faction][kw] += 1
            if kw != "gather":
                continue
            tgt = getattr(o, "target", None)
            rt = getattr(tgt, "resource_type", None)
            m = getattr(o, "mode", None) or "?"
            if rt == "resource3":
                food_modes[c.faction][m] += 1
            elif rt == "resource2":
                wood_modes[c.faction][m] += 1
    if world.time - last < 60 * 1000:
        continue
    last = world.time
    for c in comps:
        farms = [
            u
            for u in getattr(c, "units", ()) or ()
            if getattr(u, "auto_cultivate", 0)
        ]
        food_stock = [getattr(u, "resource_qty", 0) for u in farms]
        farm_stock[c.faction].append(food_stock)
    sys.stdout.flush()

for c in comps:
    f = c.faction
    print(f"=== {f} ===")
    tot = sum(food_modes[f].values())
    if tot:
        print(
            "  food modes: "
            + ", ".join(f"{m}={100.0 * v / tot:.1f}%" for m, v in food_modes[f].most_common())
        )
    tot = sum(wood_modes[f].values())
    if tot:
        print(
            "  wood modes: "
            + ", ".join(f"{m}={100.0 * v / tot:.1f}%" for m, v in wood_modes[f].most_common())
        )
    tot = sum(order_kw[f].values())
    print(
        "  order kinds: "
        + ", ".join(f"{m}={100.0 * v / tot:.1f}%" for m, v in order_kw[f].most_common())
    )
    print("  farm stock per minute:")
    for i, row in enumerate(farm_stock[f]):
        print(f"    t={(i + 1):2d}m {row}")
