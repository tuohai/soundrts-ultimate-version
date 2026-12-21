# -*- coding: utf-8 -*-
"""jl3: why is there no lumbermill?

For the franks AI: what the wood drop-off type resolves to, whether the AI
has any wood storage, and whether the lumbermill placement is blocked by the
wood reserve.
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

print("=== storage types for wood (resource index 1) ===")
print("  _storage_building_type_names(1) =", FR._storage_building_type_names(1))
print("  _storage_type_for_resource(1)   =", FR._storage_type_for_resource(1))
print("  _has_storage_for_resource(1)    =", FR._has_storage_for_resource(1))
print("  _preferred_warehouse_class()    =", FR._preferred_warehouse_class())
print("  _preferred_warehouse_class(res) =", FR._preferred_warehouse_class("resource2"))
print("  _has_dedicated_dropoff_types()  =", FR._has_dedicated_dropoff_types())

last = -1
while world.time < 16 * 60 * 1000:
    world.update()
    if world.time - last < 120 * 1000:
        continue
    last = world.time
    r = list(getattr(FR, "resources", []) or [])
    wood = r[1] // 1000 if len(r) > 1 else 0
    names = sorted(
        {
            getattr(u, "type_name", "?")
            for u in getattr(FR, "units", ()) or ()
            if getattr(u, "is_a_building", False)
        }
    )
    # Where is the wood?
    dep_places = []
    for o in FR.perception.union(getattr(FR, "memory", ()) or ()):
        if getattr(o, "resource_type", None) == "resource2":
            p = getattr(o, "place", None)
            if p is not None:
                dep_places.append((p.x, p.y, getattr(o, "qty", 0)))
    home = FR._world_place_for_unit(FR._workers[0]) if FR._workers else None
    dists = []
    if home is not None:
        for x, y, q in dep_places:
            dists.append(((home.x - x) ** 2 + (home.y - y) ** 2) ** 0.5 / 1000)
    dists.sort()
    print(
        f"t={world.time // 60000:2d}m wood={wood:4d} buildings={names} "
        f"wood_piles={len(dep_places)} dists={[round(d,1) for d in dists[:6]]}"
    )
    sys.stdout.flush()
