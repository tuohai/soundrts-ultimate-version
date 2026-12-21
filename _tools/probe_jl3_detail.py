# -*- coding: utf-8 -*-
"""jl3 per-AI detail: unit names, food curve, plan line."""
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
from soundrts.worldunit import Soldier

MAP = ROOT / "mods" / "aoe2" / "multi" / "jl3.txt"

world = World([], 42)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * PRECISION)
world._build_map()

clients = []
for i, faction in enumerate(("britons", "franks", "mongols")):
    c = DummyClient("intermediate")
    c.faction = faction
    c.alliance = str(i + 1)
    clients.append(c)
world.populate_map(clients, random_starts=False, equivalents=True)

comps = [
    p
    for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]

LIMIT = int(sys.argv[1]) * 60 * 1000 if len(sys.argv) > 1 else 20 * 60 * 1000
ticks = int(LIMIT / VIRTUAL_TIME_INTERVAL)
next_log = 0
for i in range(ticks):
    world.update()
    t = world.time
    if t >= next_log:
        next_log += 60 * 1000
        for c in comps:
            r = c.resources
            soldiers = [
                u.type_name for u in c.units if isinstance(u, Soldier)
            ]
            farms = sum(1 for u in c.units if u.type_name == "farm")
            line = getattr(c, "_line_nb", 0)
            plan = getattr(c, "_plan", [])
            cur = plan[line] if 0 <= line < len(plan) else "?"
            print(
                f"t={t/1000:5.0f}s {c.faction:9s} f={r[2]//PRECISION:4d} wd={r[1]//PRECISION:4d} "
                f"farm={farms} sol={soldiers} line={line} '{cur}' "
                f"unmet={c._plan_unmet_phase_names()} saving={c._saving_food_for_age()}"
            )
        print()
