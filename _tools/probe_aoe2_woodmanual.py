# -*- coding: utf-8 -*-
"""AoE2 jl3: can a villager actually gather wood here?  Manual test."""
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
sys.argv = saved

logging.disable(logging.WARNING)
config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()

MAPNAME = sys.argv[1] if len(sys.argv) > 1 else "jl3.txt"
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 8
SEED = int(sys.argv[3]) if len(sys.argv) > 3 else 42
WHICH = int(sys.argv[4]) if len(sys.argv) > 4 else 0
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
print("faction:", getattr(c, "faction", "?"))

# run 4 minutes so the AI has built its base
for _ in range(int((4 * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()

print("wood before:", c.resources[1] // 1000)
print("workers:", len(getattr(c, "_workers", ()) or ()))

for u in list(getattr(c, "_workers", ()) or ()):
    orders = getattr(u, "orders", ()) or ()
    kw = getattr(orders[0], "keyword", None) if orders else None
    tgt = getattr(orders[0], "target", None) if orders else None
    if kw == "gather":
        continue
    print("free worker:", getattr(u, "type_name", "?"), "kw=", kw)
    t = c._choose_gather_target(u, resource_indices=[1])
    print("   _choose_gather_target(wood) ->", t, getattr(t, "resource_type", None),
          getattr(getattr(t, "place", None), "x", None), getattr(getattr(t, "place", None), "y", None))
    if t is None:
        # dig into candidates
        origin = c._world_place_for_unit(u)
        print("   origin:", origin)
        for o in c._known_ok_deposits():
            idx = c._target_resource_index(o)
            if idx != 1:
                continue
            ok = c._worker_can_gather_deposit(u, o)
            terr = Worker._gather_terrain_ok_for_unit(u, o)
            print("     wood dep", o, "can=", ok, "terrain=", terr,
                  "place=", getattr(o, "place", None))
        break

# now manually order a worker to gather wood
u = None
for w in getattr(c, "_workers", ()) or ():
    u = w
    break
if u is not None:
    t = c._choose_gather_target(u, resource_indices=[1])
    if t is not None:
        u.take_order(["stop"])
        u.take_order(["gather", t.id])
        print("ORDERED gather on", t, "id=", t.id)
        for _ in range(int((3 * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
            world.update()
        print("wood after 3 min:", c.resources[1] // 1000)
        orders = getattr(u, "orders", ()) or ()
        print("worker order now:", [(getattr(o, "keyword", None), getattr(o, "target", None)) for o in orders])
