# -*- coding: utf-8 -*-
"""jl3: what is the 'adjacent_dropoff' that blocks the lumbermill-at-forest?

``_build_a_warehouse_for`` bails out when ``_adjacent_usable_dropoff`` finds
a finished drop-off on a neighbouring square.  This probe reports exactly
which object that is.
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

last = -1
while world.time < 6 * 60 * 1000:
    world.update()
    if world.time - last < 60 * 1000:
        continue
    last = world.time
    seen = set()
    for u in FR._workers:
        for o in getattr(u, "orders", None) or ():
            if o.keyword != "gather":
                continue
            dep = o.target
            if getattr(dep, "resource_type", None) != "resource2":
                continue
            tid = getattr(dep, "id", None) or id(dep)
            if tid in seen:
                continue
            seen.add(tid)
            place = dep.place
            res = FR._adjacent_usable_dropoff(place, "resource2")
            print(f"t={world.time // 60000}m deposit square id={place.id}")
            print(f"   square objects: {[(getattr(o2,'type_name','?'), getattr(o2,'storable_resource_types',())) for o2 in getattr(place,'objects',())]}")
            print(f"   adjacent_usable_dropoff -> {res}")
            if res:
                kind, site = res
                print(f"   kind={kind} site={getattr(site, 'type_name', None)}")
                # Which neighbour?
                for e in getattr(place, "exits", ()) or ():
                    other = getattr(e, "other_side", None)
                    dest = getattr(other, "place", None) if other else None
                    if dest is None:
                        continue
                    objs = [
                        (getattr(o2, "type_name", "?"), getattr(o2, "storable_resource_types", ()))
                        for o2 in getattr(dest, "objects", ())
                    ]
                    if any("resource2" in s for _, s in objs):
                        print(f"   NEIGHBOUR {dest.id} has {objs}")
            break
    print()
    sys.stdout.flush()
    if last > 4 * 60 * 1000:
        break
