# -*- coding: utf-8 -*-
"""jl3: where does the franks AI's food actually come from, and where does
the wood go?  Also: which food sources are even reachable?"""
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
TARGET = [c for c in comps if c.faction == "franks"][0]

# --- 1. what food sources exist? ---------------------------------------
print("=== available food sources (start) ===")
src = Counter()
for u in getattr(TARGET, "units", []) or []:
    src[getattr(u, "type_name", "?")] += 1
print(" units:", dict(src))
foodish = []
for u in getattr(TARGET, "perception", set()) | getattr(TARGET, "memory", set()):
    rt = getattr(u, "resource_type", None)
    tn = getattr(u, "type_name", None)
    if rt == "resource3" or tn in ("farm", "pasture", "orchard"):
        foodish.append((tn, getattr(u, "resource_qty", None), getattr(u, "qty", None)))
print(" perception food sources:", foodish[:20], "total", len(foodish))

# --- 2. track food source of every delivered cargo ---------------------
from soundrts.worldunit import Creature

_orig_take = Creature.take_order
food_by_src = Counter()
wood_spend = Counter()


def patched_take(self, order, *a, **k):
    pl = getattr(self, "player", None)
    if pl is TARGET and order:
        kw = str(order[0])
        what = str(order[1]) if len(order) > 1 else ""
        if kw in ("build", "train", "advance", "research"):
            wood_spend[(kw, what, world.time // 60000)] += 1
    return _orig_take(self, order, *a, **k)


Creature.take_order = patched_take

# Track what resource_type each worker gathers from over time.
src_time = Counter()
last_mode = {}
prev_food = 0
prev_wood = 0

while world.time < 16 * 60 * 1000:
    world.update()
    for u in getattr(TARGET, "_workers", ()) or ():
        orders = getattr(u, "orders", None) or ()
        o = orders[0] if orders else None
        if getattr(o, "keyword", None) != "gather":
            continue
        tn = getattr(getattr(o, "target", None), "type_name", None)
        rt = getattr(getattr(o, "target", None), "resource_type", None)
        src_time[(rt, tn, getattr(o, "mode", None))] += 1
    r = list(getattr(TARGET, "resources", []) or [])
    food = r[2] // 1000 if len(r) > 2 else 0
    wood = r[1] // 1000 if len(r) > 1 else 0
    if food - prev_food > 0:
        pass
    prev_food = food
    prev_wood = wood

print("\n=== gather target usage (worker-ticks) ===")
for k, v in src_time.most_common(18):
    print(f"  {v:6d}  {k}")

print("\n=== build/train/advance orders by minute ===")
for k, v in sorted(wood_spend.items(), key=lambda x: (x[0][2], x[0][1])):
    print(f"  {k[2]:2d}m {k[0]:8s} {k[1]:28s} x{v}")

r = list(getattr(TARGET, "resources", []) or [])
print(f"\nfinal food={r[2]//1000} wood={r[1]//1000} gold={r[0]//1000}")
