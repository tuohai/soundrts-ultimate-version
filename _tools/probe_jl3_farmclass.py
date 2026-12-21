# -*- coding: utf-8 -*-
"""jl3: is the farm's auto_cultivate really 0 on the instance?

Compares the rules class attribute with the live instance attribute and
dumps the instance __dict__ keys that differ.
"""
from pathlib import Path
import os
import sys

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from soundrts import config

config.mods = "aoe2"

from soundrts.lib.resource import res

res.set_mods("aoe2")
res.load_rules_and_ai()

from soundrts.definitions import VIRTUAL_TIME_INTERVAL, rules
from soundrts.lib.nofloat import PRECISION
from soundrts.world import World
from soundrts.worldclient import DummyClient
from soundrts.worldplayercomputer import Computer

MAP = ROOT / "mods" / "aoe2" / "multi" / "jl3.txt"

world = World([], 42)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * PRECISION)
world._build_map()

clients = []
for i, (fac, ai) in enumerate(
    [("britons", "intermediate"), ("franks", "intermediate"), ("mongols", "intermediate")],
    start=1,
):
    c = DummyClient(ai)
    c.faction = fac
    c.alliance = str(i)
    clients.append(c)
world.populate_map(clients, random_starts=False, equivalents=True)

comps = [
    p
    for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]

fc = rules.unit_class("farm")
print("RULES CLASS farm: auto_cultivate=%r auto_production=%r is_gather=%r "
      "resource_volume_max=%r resource_volume_start=%r production_qty=%r "
      "production_cost=%r"
      % (getattr(fc, "auto_cultivate", "<none>"),
         getattr(fc, "auto_production", "<none>"),
         getattr(fc, "is_gather", "<none>"),
         getattr(fc, "resource_volume_max", "<none>"),
         getattr(fc, "resource_volume_start", "<none>"),
         getattr(fc, "production_qty", "<none>"),
         getattr(fc, "production_cost", "<none>")))

LIMIT = int(sys.argv[1]) * 60 * 1000 if len(sys.argv) > 1 else 8 * 60 * 1000
ticks = int(LIMIT / VIRTUAL_TIME_INTERVAL)
done = False
for i in range(ticks):
    world.update()
    if done:
        continue
    for c in comps:
        if c.faction != "britons":
            continue
        for u in c.units:
            if u.type_name != "farm":
                continue
            print("INSTANCE farm: auto_cultivate=%r auto_production=%r is_gather=%r "
                  "resource_volume_max=%r resource_volume_start=%r production_qty=%r "
                  "resource_qty=%r"
                  % (getattr(u, "auto_cultivate", "<none>"),
                     getattr(u, "auto_production", "<none>"),
                     getattr(u, "is_gather", "<none>"),
                     getattr(u, "resource_volume_max", "<none>"),
                     getattr(u, "resource_volume_start", "<none>"),
                     getattr(u, "production_qty", "<none>"),
                     getattr(u, "resource_qty", "<none>")))
            own = {k: v for k, v in u.__dict__.items()
                   if k in ("auto_cultivate", "auto_production", "is_gather",
                            "resource_volume_max", "resource_volume_start",
                            "production_qty", "resource_qty",
                            "current_production_mode", "is_producing")}
            print("INSTANCE __dict__ overrides:", own)
            print("class is", type(u).__name__)
            done = True
            break
