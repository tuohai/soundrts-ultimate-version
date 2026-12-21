# -*- coding: utf-8 -*-
"""jl3 in the exact 2-player configuration used by the regression test."""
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

from soundrts.definitions import VIRTUAL_TIME_INTERVAL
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

MIL_BUILDINGS = (
    "barracks", "briton_barracks", "frank_barracks",
    "archery_range", "briton_archery", "frank_archery",
    "stables", "briton_stable", "frank_stable",
)

LIMIT = int(sys.argv[1]) * 60 * 1000 if len(sys.argv) > 1 else 32 * 60 * 1000
ticks = int(LIMIT / VIRTUAL_TIME_INTERVAL)
next_log = 0
first_mil = {}
first_army = {}
max_army = {}
for i in range(ticks):
    world.update()
    t = world.time
    for c in comps:
        names = {u.type_name for u in c.units}
        if c.faction not in first_mil and (names & set(MIL_BUILDINGS)):
            first_mil[c.faction] = t
        a = sum(1 for u in c.units if isinstance(u, Soldier))
        max_army[c.faction] = max(max_army.get(c.faction, 0), a)
        if c.faction not in first_army and a >= 4:
            first_army[c.faction] = t
    if t >= next_log:
        next_log += 120 * 1000
        for c in comps:
            r = c.resources
            farms = sum(1 for u in c.units if u.type_name == "farm")
            sol = [u.type_name for u in c.units if isinstance(u, Soldier)]
            line = getattr(c, "_line_nb", 0)
            plan = getattr(c, "_plan", [])
            cur = plan[line] if 0 <= line < len(plan) else "?"
            print(
                f"t={t/1000:5.0f}s {c.faction:9s} f={r[2]//PRECISION:4d} wd={r[1]//PRECISION:4d} "
                f"farm={farms} sol={sol} line={line} '{cur}' up={','.join(c.upgrades)}"
            )
        print()

print("=== EVENTS ===")
for c in comps:
    f = c.faction
    print(
        f"{f:9s} mil_building={first_mil.get(f)} army4={first_army.get(f)} "
        f"max_army={max_army.get(f, 0)} final_up={','.join(c.upgrades)}"
    )
