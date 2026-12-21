# -*- coding: utf-8 -*-
"""jl1 时间线诊断：记录中级 AI 每 30 秒的食物/木头/建筑。"""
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

LIMIT = 20 * 60 * 1000
ticks = int(LIMIT / VIRTUAL_TIME_INTERVAL)
next_log = 0
for i in range(ticks):
    world.update()
    t = world.time
    if t >= next_log:
        next_log += 30 * 1000
        for c in comps:
            names = {}
            for u in c.units:
                n = u.type_name
                names[n] = names.get(n, 0) + 1
            interesting = {
                k: v
                for k, v in names.items()
                if k in ("farm", "mill", "barracks", "buildingsite", "town_center",
                        "house", "peasant", "militia", "scout_cavalry")
            }
            print(
                f"t={t/1000:6.0f}s {c.faction:9s} "
                f"food={c.resources[2]//PRECISION:4d} wood={c.resources[1]//PRECISION:4d} "
                f"gold={c.resources[0]//PRECISION:4d} "
                f"upg={list(c.upgrades)} {interesting}"
            )
    if all("feudal_age" in c.upgrades for c in comps):
        break

print()
for c in comps:
    print(f"{c.faction}: upgrades={list(c.upgrades)}")
