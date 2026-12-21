# -*- coding: utf-8 -*-
"""Print the starting units of the jl1 computers and which one is the explorer."""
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

from soundrts.definitions import VIRTUAL_TIME_INTERVAL, rules
from soundrts.lib.nofloat import PRECISION
from soundrts.world import World
from soundrts.worldclient import DummyClient
from soundrts.worldplayercomputer import Computer, value_as_an_explorer
from soundrts.worldunit import Soldier

MAP = ROOT / "mods" / "aoe2" / "multi" / "jl1.txt"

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
world.populate_map([p1, p2], random_starts=False, equivalents=True)

comps = [
    p
    for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]

for ci, c in enumerate(comps):
    print(f"--- ai{ci} {c.faction} starting units ---")
    for u in c.units:
        print(
            f"  {getattr(u, 'type_name', '?'):24s} "
            f"speed={getattr(u, 'speed', 0)} hp={getattr(u, 'hp', 0)} "
            f"isSoldier={isinstance(u, Soldier)} "
            f"explorerKey={value_as_an_explorer(u)[0]}"
        )
    print("  best_explorers:", [
        (getattr(u, "type_name", "?"), value_as_an_explorer(u)[0])
        for u in c.best_explorers()[:5]
    ])

# also print map starting units for the map
print("--- rules: scout_cavalry requirements ---")
sc = rules.unit_class("scout_cavalry")
print("scout_cavalry:", sc, "requirements:", getattr(sc, "requirements", None))
