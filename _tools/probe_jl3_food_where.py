# -*- coding: utf-8 -*-
"""jl3: where does the food go?

Chinese food *drops* by 20-26/min.  This probe accounts for every food
unit: harvested, delivered, lost, and spent.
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
    setattr(logging, "n", lambda *a, **k: None)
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
CN = [c for c in comps if c.faction == "chinese"][0]

# Where does a food worker actually deliver?
deliveries = {}
prev_food = None
last = -1
while world.time < 12 * 60 * 1000:
    world.update()
    for u in getattr(CN, "_workers", ()) or ():
        orders = getattr(u, "orders", None) or ()
        o = orders[0] if orders else None
        if getattr(o, "keyword", None) != "gather":
            continue
        st = getattr(o, "storage", None)
        if st is None:
            continue
        tn = getattr(st, "type_name", None)
        deliveries[tn] = deliveries.get(tn, 0) + 1
    if world.time - last < 60 * 1000:
        continue
    last = world.time
    food = CN.resources[2] // 1000 if len(CN.resources) > 2 else 0
    delta = "" if prev_food is None else f" d={food - prev_food:+d}"
    prev_food = food
    # farm stock
    farmstock = []
    for u in getattr(CN, "units", ()) or ():
        if getattr(u, "type_name", None) == "farm":
            farmstock.append(getattr(u, "resource_qty", 0) // 1000)
    # cargo in flight
    inflight = 0
    for u in getattr(CN, "_workers", ()) or ():
        c = getattr(u, "cargo", None)
        if c and c[0] == "resource3":
            inflight += c[1] // 1000
    print(
        f"t={world.time // 60000:2d}m food={food:4d}{delta} "
        f"farm_stock={farmstock} inflight={inflight} "
        f"deliveries={deliveries}"
    )
    sys.stdout.flush()
