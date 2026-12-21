# -*- coding: utf-8 -*-
"""jl3: the wood triangle.

For each wood deposit the lumberjacks use:
  * distance from the town center
  * whether a drop-off already stands within one square
  * where the lumberjack actually delivers the wood (which building)

This is the data that decides whether a lumbermill is worth building.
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

# Town center place
tc_place = None
for u in FR.units:
    if getattr(u, "type_name", None) == "town_center":
        tc_place = u.place
        break
print(f"town center at {tc_place.id if tc_place else None}")

use = Counter()
deliver = Counter()
last = -1
while world.time < 10 * 60 * 1000:
    world.update()
    for u in getattr(FR, "_workers", ()) or ():
        orders = getattr(u, "orders", None) or ()
        o = orders[0] if orders else None
        if getattr(o, "keyword", None) != "gather":
            continue
        tgt = getattr(o, "target", None)
        if getattr(tgt, "resource_type", None) != "resource2":
            continue
        p = tgt.place
        d = (
            int(((tc_place.x - p.x) ** 2 + (tc_place.y - p.y) ** 2) ** 0.5 / PRECISION)
            if tc_place
            else 0
        )
        use[d] += 1
        st = getattr(o, "storage", None)
        if st is not None:
            deliver[getattr(st, "type_name", "?")] += 1
    if world.time - last < 30 * 1000:
        continue
    last = world.time
    print(f"t={world.time // 60000:2d}m deposit_dist_ticks={dict(sorted(use.items()))}")
    print(f"        delivery={dict(deliver)}")
    sys.stdout.flush()

print()
print("=== all wood deposits vs town center ===")
for o in FR.perception.union(FR.memory):
    if getattr(o, "resource_type", None) != "resource2":
        continue
    p = o.place
    d = int(((tc_place.x - p.x) ** 2 + (tc_place.y - p.y) ** 2) ** 0.5 / PRECISION)
    adj = FR._adjacent_usable_dropoff(p, "resource2")
    print(
        f"  dist={d:3d} qty={getattr(o, 'qty', 0) // 1000:4d} "
        f"adjacent_dropoff={bool(adj)}"
    )
