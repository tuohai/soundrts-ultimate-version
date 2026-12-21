# -*- coding: utf-8 -*-
"""AoE2 jl3: why does _cultivate_missing_wood() return 0?"""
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
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 4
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

orig = Computer._cultivate_missing_wood


def patched(self):
    if self is c and self.world.time > 100000:
        print("MANUAL RE-IMPL:")
        for u in getattr(self, "units", ()) or ():
            ac = getattr(u, "auto_cultivate", 0)
            if not ac:
                continue
            print(
                "  unit auto_cultivate=", ac,
                "type=", getattr(u, "type_name", "?"),
                "is_producing=", getattr(u, "is_producing", False),
                "orders=", len(getattr(u, "orders", ()) or ()),
                "qty=", getattr(u, "resource_qty", 0),
                "prod_cost=", getattr(u, "production_cost", None),
                "type_prod_cost=", getattr(getattr(u, "type", None), "production_cost", None),
            )
        r = orig(self)
        print("  RESULT =", r)
        return r
    return orig(self)


Computer._cultivate_missing_wood = patched

for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
