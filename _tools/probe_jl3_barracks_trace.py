# -*- coding: utf-8 -*-
"""jl3: why is the barracks never built?

Traces the 175-wood barracks: how much wood the AI has, what the get line
asks for, and whether the *plan* even places the barracks.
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

print("=== FRANKS PLAN ===")
print("plan lines:")
for i, line in enumerate(getattr(FR, "plan", []) or []):
    print(f"  [{i}] {line!r}")

last = -1
while world.time < 20 * 60 * 1000:
    world.update()
    if world.time - last < 120 * 1000:
        continue
    last = world.time
    r = list(getattr(FR, "resources", []) or [])
    wood = r[1] // 1000 if len(r) > 1 else 0
    food = r[2] // 1000 if len(r) > 2 else 0
    try:
        pg, pw = FR._plan_next_production_building_cost(ignore_age_defer=True)
        pw //= 1000
    except Exception as e:
        pg, pw = -1, f"ERR {e}"
    try:
        reserve = FR._plan_expensive_wood_reserve(ignore_age_defer=True) // 1000
    except Exception:
        reserve = "ERR"
    try:
        line = (FR.plan or [])[getattr(FR, "_line_nb", 0)]
    except Exception:
        line = "?"
    try:
        unmet = FR._plan_unmet_phase_names(lookahead=True)
    except Exception:
        unmet = "ERR"
    try:
        want = FR._plan_production_type_names()
    except Exception:
        want = "ERR"
    print(
        f"t={world.time // 60000:2d}m wood={wood:4d} food={food:4d} "
        f"pg={pg} pw={pw} reserve={reserve} line={line!r} unmet={unmet}"
    )
    print(f"      plan_types={want}")
    sys.stdout.flush()
