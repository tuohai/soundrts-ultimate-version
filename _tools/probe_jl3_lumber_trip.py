# -*- coding: utf-8 -*-
"""jl3: measure a lumberjack's actual round trip.

For each lumberjack: how far is the wood pile from the drop-off, how long
does the trip take, and how much wood actually arrives per minute.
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

mode_time = Counter()
mode_count = Counter()
last_t = None
last_pos = {}

while world.time < 10 * 60 * 1000:
    world.update()
    now = world.time
    for u in getattr(FR, "_workers", ()) or ():
        orders = getattr(u, "orders", None) or ()
        o = orders[0] if orders else None
        if getattr(o, "keyword", None) != "gather":
            continue
        tgt = getattr(o, "target", None)
        if getattr(tgt, "resource_type", None) != "resource2":
            continue
        mode = getattr(o, "mode", None) or "?"
        mode_count[mode] += 1
        if last_t is not None:
            dt = (now - last_t) / 1000.0
            p = last_pos.get(id(u))
            if p is not None:
                moved = ((u.x - p[0]) ** 2 + (u.y - p[1]) ** 2) ** 0.5
                # Only count as "walking" when it actually moved.
                if moved > 50:
                    mode_time[mode] += dt
    last_t = now
    for u in getattr(FR, "_workers", ()) or ():
        last_pos[id(u)] = (u.x, u.y)

print("=== lumberjack time by gather mode (worker-seconds) ===")
total = sum(mode_time.values())
for m, t in mode_time.most_common():
    print(f"  {m:12s} {t:8.0f}s  ({100.0 * t / max(total, 1):5.1f}%)")
print(f"  TOTAL       {total:8.0f}s")
print()
print("=== mode counts (ticks) ===")
for m, c in mode_count.most_common():
    print(f"  {m:12s} {c}")

# Where is the wood pile relative to the town?
home = FR._world_place_for_unit(FR._workers[0]) if FR._workers else None
print(f"\n=== distances from home (tiles) ===")
piles = []
for o in FR.perception.union(getattr(FR, "memory", ()) or ()):
    if getattr(o, "resource_type", None) != "resource2":
        continue
    p = getattr(o, "place", None)
    if p is None:
        continue
    d = ((home.x - p.x) ** 2 + (home.y - p.y) ** 2) ** 0.5 / PRECISION if home else 0
    piles.append((round(d, 1), getattr(o, "qty", 0)))
piles.sort()
print(f"  {piles[:12]}")
