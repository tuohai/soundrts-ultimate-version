# -*- coding: utf-8 -*-
"""jl3: measure the food gather cycle per worker (walk, gather, walk back)."""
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
TARGET = [c for c in comps if c.faction == "franks"][0]

# Track per-worker transitions in the food gather cycle.
last_mode = {}
cycle = defaultdict(Counter)
START = 6 * 60 * 1000
last_t = 0
food_in = 0
prev_food = 0
farm_dist = {}
tc = None
for u in getattr(TARGET, "units", []) or []:
    if getattr(u, "type_name", None) == "town_center":
        tc = u
        break

while world.time < 15 * 60 * 1000:
    world.update()
    t = world.time
    if t < START:
        continue
    dt = (t - last_t) / 1000.0
    last_t = t
    for u in getattr(TARGET, "_workers", ()) or ():
        orders = getattr(u, "orders", None) or ()
        o = orders[0] if orders else None
        kw = getattr(o, "keyword", None)
        idx = TARGET._target_resource_index(getattr(o, "target", None))
        mode = getattr(o, "mode", None) if kw == "gather" else None
        key = (idx if idx is not None else -1, mode if mode else ("other:" + str(kw)))
        prev = last_mode.get(u.id)
        if prev is not None and prev != key:
            cycle[key][f"from {prev}"] += 1
        last_mode[u.id] = key

    r = list(getattr(TARGET, "resources", []) or [])
    food = r[2] // 1000 if len(r) > 2 else 0
    food_in += max(0, food - prev_food)
    prev_food = food

print("=== state transitions (6m..15m) ===")
for key, trans in sorted(cycle.items(), key=lambda x: -sum(x[1].values())):
    print(f"  {key}: {dict(trans)}")

print(f"\ntotal food banked 6m..15m: {food_in}")

# distance farm <-> TC
print("\n=== farm distances to TC ===")
for u in getattr(TARGET, "units", []) or []:
    if getattr(u, "type_name", None) == "farm" and tc is not None:
        d = ((u.place.x - tc.place.x) ** 2 + (u.place.y - tc.place.y) ** 2) ** 0.5
        print(f"    farm at ({u.place.x},{u.place.y}) dist={d:.1f}")
