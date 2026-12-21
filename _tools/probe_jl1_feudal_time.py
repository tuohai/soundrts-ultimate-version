# -*- coding: utf-8 -*-
"""jl1 诊断3：精确记录中级 AI 点封建的时刻，以及各阶段的食物/木头。"""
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

LIMIT = 22 * 60 * 1000
ticks = int(LIMIT / VIRTUAL_TIME_INTERVAL)
for i in range(ticks):
    world.update()
    t = world.time
    for c in comps:
        if "feudal_age" in c.upgrades and not getattr(c, "_feudal_logged", False):
            c._feudal_logged = True
            print(
                f"### {c.faction} FEUDAL at {t/1000:.1f}s "
                f"res={[r//PRECISION for r in c.resources]}"
            )
    if all(getattr(c, "_feudal_logged", False) for c in comps):
        break

print()
for c in comps:
    farms = sum(1 for u in c.units if u.type_name in ("farm", "pasture"))
    barracks = sum(1 for u in c.units if "barracks" in u.type_name)
    sites = sum(1 for u in c.units if u.type_name == "buildingsite")
    print(
        f"{c.faction}: upgrades={list(c.upgrades)} res={[r//PRECISION for r in c.resources]} "
        f"farms={farms} barracks={barracks} sites={sites}"
    )
