# -*- coding: utf-8 -*-
"""AoE2 jl3: are there any wood deposits, and does the AI know them?"""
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
    from soundrts.worldresource import Deposit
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

all_deposits = [
    o for o in world.objects if isinstance(o, Deposit)
]
by_type = {}
for o in all_deposits:
    by_type.setdefault(getattr(o, "resource_type", None), []).append(o)
print("map deposits by resource_type:")
for k, v in by_type.items():
    print(f"   {k}: {len(v)}")

home = c.town_center if getattr(c, "town_center", None) else None
print("tc:", getattr(home, "place", None))

known = c._known_ok_deposits()
print("known_ok_deposits:", len(known))
for o in known:
    print(
        "   ", getattr(o, "resource_type", None),
        getattr(o, "place", None),
        "qty=", getattr(o, "resource_qty", None),
    )

last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 60000:
        continue
    last[0] = t
    kn = c._known_ok_deposits()
    wood_known = [
        o for o in kn if c._target_resource_index(o) == 1
    ]
    print(
        f"t={t//1000}s known={len(kn)} wood_known={len(wood_known)} "
        f"wood={c.resources[1]//1000} food={c.resources[2]//1000} "
        f"scout_orders={[(getattr(u.orders[0],'keyword',None) if getattr(u,'orders',None) else None) for u in getattr(c,'units',()) if not getattr(u,'is_a_building',False)]}"
    )
