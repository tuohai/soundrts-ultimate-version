# -*- coding: utf-8 -*-
"""jl3: are exit-neighbour squares really adjacent?

``_adjacent_usable_dropoff`` treats a drop-off on an *exit* neighbour as
"close enough" and refuses to build a lumbermill.  This probe reports the
square ids and the real path distance, to see whether that neighbour is
really one square away.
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
SW = world.square_width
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

print("=== grid layout: square id -> (gx, gy) ===")
grid = getattr(world, "grid", None)
for sq in world.squares:
    print(
        f"  sq {sq.id!s:>3s} at ({float(sq.x) / SW:5.2f},{float(sq.y) / SW:5.2f})sw "
        f"type={getattr(sq, 'type_name', '?')}"
    )

print("\n=== town center & wood deposit squares ===")
tc = None
for u in FR.units:
    if getattr(u, "type_name", None) == "town_center":
        tc = u
        break
dep = None
for o in FR.perception.union(FR.memory):
    if getattr(o, "resource_type", None) == "resource2" and getattr(o, "qty", 0) > 0:
        dep = o
        break
print(f"  TC   sq={tc.place.id!s} at ({float(tc.place.x)/SW:.2f},{float(tc.place.y)/SW:.2f})sw")
print(f"  WOOD sq={dep.place.id!s} at ({float(dep.place.x)/SW:.2f},{float(dep.place.y)/SW:.2f})sw")
try:
    d = dep.place.shortest_path_distance_to(tc.place, FR, avoid=True)
except Exception as e:
    d = f"ERR {e}"
print(f"  path wood->TC = {d} units = {d/SW:.2f} square-widths")

print("\n=== exits of the wood square ===")
for e in getattr(dep.place, "exits", ()) or ():
    other = getattr(e, "other_side", None)
    dp = getattr(other, "place", None) if other else None
    if dp is None:
        print("  exit -> (no place)")
        continue
    objs = [
        getattr(o2, "type_name", "?")
        for o2 in getattr(dp, "objects", ())
    ]
    try:
        pd = dp.shortest_path_distance_to(dep.place, FR, avoid=True)
    except Exception as ex:
        pd = f"ERR {ex}"
    print(
        f"  exit -> sq {dp.id!s:>3s} at ({float(dp.x)/SW:5.2f},{float(dp.y)/SW:5.2f})sw "
        f"path={pd} objects={objs}"
    )
