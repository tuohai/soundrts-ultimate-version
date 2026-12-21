# -*- coding: utf-8 -*-
"""jl3: what food sources exist near each intermediate AI base?"""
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
    from soundrts.worldresource import Deposit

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

for c in comps:
    tc = None
    for u in getattr(c, "units", []) or []:
        if getattr(u, "type_name", None) in ("town_center", "frank_town_center"):
            tc = u
            break
    print(f"=== {c.faction} ===")
    foods = []
    for u in getattr(c, "perception", set()) | getattr(c, "memory", set()):
        rt = getattr(u, "resource_type", None)
        tn = getattr(u, "type_name", None)
        if rt == "resource3":
            d = None
            if tc is not None and getattr(u, "place", None) is not None:
                d = ((u.place.x - tc.place.x) ** 2 + (u.place.y - tc.place.y) ** 2) ** 0.5
            foods.append((tn, getattr(u, "qty", None), round(d, 1) if d else None))
    foods.sort(key=lambda x: (x[2] if x[2] is not None else 9999))
    for f in foods[:14]:
        print("   ", f)
    print("    total food deposits in perception:", len(foods))

# also dump the map's food deposits per region
print("\n=== all resource3 deposits on the map ===")
seen = set()
for u in world.objects:
    rt = getattr(u, "resource_type", None)
    if rt == "resource3" and id(u) not in seen:
        seen.add(id(u))
        print(
            f"    {getattr(u,'type_name','?'):14s} qty={getattr(u,'qty','?')} "
            f"at=({getattr(u.place,'x','?')},{getattr(u.place,'y','?')})"
        )
