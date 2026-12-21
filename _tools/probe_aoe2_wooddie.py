# -*- coding: utf-8 -*-
"""AoE2 jl3: why does a wood gather order die?"""
from __future__ import annotations

import logging
import os
import sys
import warnings
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

saved = sys.argv
sys.argv = [saved[0] if saved else "probe"]
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    from soundrts import config
    from soundrts.definitions import VIRTUAL_TIME_INTERVAL, rules
    from soundrts.lib.resource import res
    from soundrts.world import World
    from soundrts.worldclient import DummyClient
    from soundrts.worldplayercomputer import Computer
    from soundrts.worldunit import Worker
sys.argv = saved

logging.disable(logging.WARNING)
config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()

MAPNAME = sys.argv[1] if len(sys.argv) > 1 else "jl3.txt"
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 42
WHICH = int(sys.argv[3]) if len(sys.argv) > 3 else 0
MAP = ROOT / "mods" / "aoe2" / "multi" / MAPNAME

world = World([], SEED)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * 1000)
world._build_map()

p1 = DummyClient("intermediate")
p1.faction = "britons"
p1.alliance = "1"
p2 = DummyClient("intermediate")
p2.faction = "franks"
p2.alliance = "2"
world.populate_map([p1, p2], random_starts=False, equivalents=True)

comps = [
    x for x in world.players
    if isinstance(x, Computer) and getattr(x, "AI_type", None) == "intermediate"
]
c = comps[WHICH]
print("faction:", getattr(c, "faction", "?"), "square_width:", world.square_width)

for _ in range(int((4 * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()

print("workers:", len(getattr(c, "_workers", ()) or ()))
for u in getattr(c, "_workers", ()) or ():
    place = c._world_place_for_unit(u)
    print("  worker at", place.x, place.y,
          "can_gather_deposit=", getattr(u, "can_gather_deposit", None))

# find nearest wood deposit and check adjacency
wood_deps = [o for o in c._known_ok_deposits() if c._target_resource_index(o) == 1]
print("wood deposits known:", len(wood_deps))
for o in sorted(wood_deps, key=lambda o: o.place.id)[:6]:
    p = o.place
    neigh = [(n.x, n.y) for n in (p.neighbors or ()) if n is not None]
    print(f"   dep id={o.id} at {p.x},{p.y} qty={getattr(o,'resource_qty',None)} neigh={neigh}")

u = None
for w in getattr(c, "_workers", ()) or ():
    u = w
    break
t = c._choose_gather_target(u, resource_indices=[1])
print("chosen wood target:", t, "id=", getattr(t, "id", None),
      "at", getattr(getattr(t, "place", None), "x", None),
      getattr(getattr(t, "place", None), "y", None))
print("worker pos:", c._world_place_for_unit(u).x, c._world_place_for_unit(u).y)
print("worker can_gather_deposit:", getattr(u, "can_gather_deposit", None))
print("gather_stand_place:", Worker.gather_stand_place(u, t) if hasattr(Worker, "gather_stand_place") else "n/a")

u.take_order(["stop"])
u.take_order(["gather", t.id])
for i in range(200):
    world.update()
    if i % 20 == 0:
        orders = getattr(u, "orders", ()) or ()
        print(f"  tick{i} pos={c._world_place_for_unit(u).x},{c._world_place_for_unit(u).y} "
              f"orders={[(getattr(o,'keyword',None), getattr(o,'target',None)) for o in orders]}")
print("wood after:", c.resources[1] // 1000)
