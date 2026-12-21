"""jl3: post-feudal plan state machine for one AI.

Usage: python _tools/probe_jl3_planstate.py [minutes] [faction]
"""
from __future__ import annotations

import os
import sys
import warnings
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

saved = sys.argv
sys.argv = [saved[0] if saved else "probe"]
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    from soundrts import config
    from soundrts.definitions import VIRTUAL_TIME_INTERVAL, rules
    from soundrts.lib.nofloat import PRECISION as P
    from soundrts.lib.resource import res
    from soundrts.world import World
    from soundrts.worldclient import DummyClient
    from soundrts.worldplayercomputer import Computer
    from soundrts.worldunit import Soldier
sys.argv = saved

config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()

MAP = ROOT / "mods" / "aoe2" / "multi" / "jl3.txt"
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 20
WATCH = sys.argv[2] if len(sys.argv) > 2 else "mongols"

world = World([], 42)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * P)
world._build_map()

clients = []
for i, fac in enumerate(["britons", "franks", "chinese", "mongols"], start=1):
    c = DummyClient("intermediate")
    c.faction = fac
    c.alliance = str(i)
    clients.append(c)
world.populate_map(clients, random_starts=False, equivalents=True)

comps = [
    p
    for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]
target = next(c for c in comps if c.faction == WATCH)


def btypes(c):
    return [
        getattr(u, "type_name", "?")
        for u in c.units
        if getattr(u, "is_a_building", False)
    ]


def army(c):
    return [u.type_name for u in c.units if isinstance(u, Soldier)]


last = -1
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    minute = int(world.time / 60000)
    if minute == last:
        continue
    last = minute
    if minute % 2:
        continue
    c = target
    line = c._plan[c._line_nb]
    print(
        f"t={minute:3d}m line_nb={c._line_nb} line={line!r} "
        f"upg={list(getattr(c,'upgrades',()) or ())} "
        f"gold={c.resources[0]//P:4d} food={c.resources[2]//P:4d} wood={c.resources[1]//P:4d} "
        f"save_food={c._saving_food_for_age()} "
        f"defer_militia={c._defer_plan_get_token('militia', saving_for_feudal=c._saving_food_for_age())} "
        f"defer_archer={c._defer_plan_get_token('aoe_archer', saving_for_feudal=c._saving_food_for_age())} "
        f"build={btypes(c)} army={army(c)} "
        f"nb_militia={c.nb('militia')} nb_archer={c.nb('aoe_archer')} "
        f"nb_barracks={c.nb('barracks')} nb_range={c.nb('archery_range')}"
    )
