# -*- coding: utf-8 -*-
"""Print jl3 starting units and the explorer ranking (HEAD semantics)."""
import os
import sys
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from soundrts import config

config.mods = "aoe2"

from soundrts.lib.resource import res

res.set_mods("aoe2")
res.load_rules_and_ai()

from soundrts.definitions import rules
from soundrts.lib.nofloat import PRECISION
from soundrts.world import World
from soundrts.worldclient import DummyClient
from soundrts.worldplayercomputer import Computer
from soundrts.worldunit import Soldier

MAP = ROOT / "mods" / "aoe2" / "multi" / "jl3.txt"


def head_key(u):
    air = 1 if u.airground_type == "air" else 0
    not_air_ferry = 0 if air and getattr(u, "transport_capacity", 0) > 0 else 1
    return ((air, not_air_ferry, u.speed, u.hp), u.id)


world = World([], 42)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * PRECISION)
world._build_map()
p1 = DummyClient("intermediate")
p1.faction = "britons"
p1.alliance = "1"
p2 = DummyClient("intermediate")
p2.faction = "franks"
p2.alliance = "2"
p3 = DummyClient("intermediate")
p3.faction = "mongols"
p3.alliance = "3"
world.populate_map([p1, p2, p3], random_starts=False, equivalents=True)

comps = [
    p
    for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]
for ci, c in enumerate(comps):
    print(f"--- ai{ci} {c.faction} starting units ---")
    for u in c.units:
        print(
            f"  {getattr(u, 'type_name', '?'):22s} speed={getattr(u, 'speed', 0):5d} "
            f"hp={getattr(u, 'hp', 0):8d} soldier={isinstance(u, Soldier)} "
            f"headKey={head_key(u)[0]}"
        )
