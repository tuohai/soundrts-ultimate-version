# -*- coding: utf-8 -*-
"""jl3: which wood piles do the lumberjacks actually target?

The nearest pile is 12 tiles away.  If the AI sends its lumberjacks to the
24-43 tile piles instead, that is a targeting bug worth far more than any
building placement tweak.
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
FR = [c for c in comps if c.faction == "franks"][0]

targets = Counter()
last = -1
while world.time < 8 * 60 * 1000:
    world.update()
    if world.time - last < 30 * 1000:
        continue
    last = world.time
    for u in getattr(FR, "_workers", ()) or ():
        orders = getattr(u, "orders", None) or ()
        o = orders[0] if orders else None
        if getattr(o, "keyword", None) != "gather":
            continue
        tgt = getattr(o, "target", None)
        if getattr(tgt, "resource_type", None) != "resource2":
            continue
        p = getattr(tgt, "place", None)
        if p is None:
            continue
        w = getattr(u, "place", None) or getattr(u, "_place", None)
        d = 0
        if w is not None:
            d = int(((w.x - p.x) ** 2 + (w.y - p.y) ** 2) ** 0.5 / PRECISION)
        targets[d] += 1

print("=== target pile distance histogram (worker-ticks) ===")
for d, c in sorted(targets.items()):
    print(f"  {d:3d} tiles : {c}")

# What does _reachable_deposits offer, and in what order?
print("\n=== _reachable_deposits(wood) ===")
try:
    origin = FR._worker_origin_for_gather()
    print(f"  origin = {origin}")
    for d, mode in FR._reachable_deposits(origin, 1):
        p = d.place
        dist = int(
            ((origin.x - p.x) ** 2 + (origin.y - p.y) ** 2) ** 0.5 / PRECISION
        )
        print(f"  dist={dist:3d} mode={mode} qty={getattr(d, 'qty', 0)}")
except Exception as e:
    print(f"  ERR {e}")
