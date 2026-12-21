# -*- coding: utf-8 -*-
"""jl3: consolidated diagnosis.

1. Does the AI ever perceive the orchards (berry bushes)?
2. Are the farms recultivated, and how much food capacity is left?
3. Where does the remaining gather churn come from?
"""
from __future__ import annotations

import logging
import os
import sys
import traceback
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

orchards = []
for sq in getattr(world, "squares", ()) or ():
    for o in getattr(sq, "objects", ()) or ():
        if getattr(o, "type_name", None) == "orchard":
            orchards.append(o)

# --- churn attribution ---------------------------------------------------
from soundrts.worldunit import Creature

_orig_take = Creature.take_order
callers = Counter()


def patched_take(self, order, *a, **k):
    try:
        if getattr(self, "player", None) is TARGET and order and str(order[0]) == "gather":
            stack = [
                f"{f.filename.rsplit(chr(92), 1)[-1].rsplit('/', 1)[-1]}:{f.lineno}:{f.name}"
                for f in traceback.extract_stack()
                if "soundrts" in f.filename
            ][-3:]
            callers[" <- ".join(reversed(stack))] += 1
    except Exception:
        pass
    return _orig_take(self, order, *a, **k)


Creature.take_order = patched_take

MINUTE = 60 * 1000
next_mark = 3 * MINUTE
prev_food = 0
while world.time < 12 * MINUTE:
    world.update()
    if world.time >= next_mark:
        m = next_mark // MINUTE
        r = list(getattr(TARGET, "resources", []) or [])
        food = r[2] // 1000 if len(r) > 2 else 0
        wood = r[1] // 1000 if len(r) > 1 else 0
        farms = [
            u
            for u in getattr(TARGET, "units", []) or []
            if getattr(u, "type_name", None) == "farm"
        ]
        alive = [f for f in farms if getattr(f, "resource_qty", 0) > 0]
        cap = sum(getattr(f, "resource_qty", 0) for f in farms) // 1000
        perc = sum(
            1
            for o in orchards
            if o in getattr(TARGET, "perception", set())
            or o in getattr(TARGET, "memory", set())
        )
        print(
            f"{m:2d}m food={food:4d}({food - prev_food:+3d}) wood={wood:3d} "
            f"farms={len(farms)} alive={len(alive)} farm_food_left={cap:4d} "
            f"orchards_seen={perc}/{len(orchards)} "
            f"cult_need={TARGET._cultivate_missing_wood()//1000}"
        )
        prev_food = food
        next_mark += MINUTE
        sys.stdout.flush()

print("\n=== churn callers (franks, 3m..12m) ===")
for k, v in callers.most_common(10):
    print(f"  {v:5d}  {k}")

# how much orchard food is left / was ever used?
print("\n=== orchard state at end ===")
for o in orchards:
    print(
        f"    ({o.place.x},{o.place.y}) qty_left={o.qty//1000} "
        f"seen={o in getattr(TARGET,'perception',set()) or o in getattr(TARGET,'memory',set())}"
    )
