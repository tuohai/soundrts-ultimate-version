# -*- coding: utf-8 -*-
"""复刻 jl1 测试的检测逻辑，打印检测到的 feudal_at 与 world.time。"""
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
from soundrts.worldunit import BuildingSite

MAP = ROOT / "mods" / "aoe2" / "multi" / "jl1.txt"


def _has_or_researching_feudal(player):
    if "feudal_age" in (getattr(player, "upgrades", None) or []):
        return True
    for u in list(getattr(player, "units", []) or []):
        orders = getattr(u, "orders", None) or ()
        if not orders:
            continue
        o = orders[0]
        if getattr(o, "keyword", None) != "advance":
            continue
        t = getattr(o, "type", None)
        tn = getattr(t, "__name__", None) or getattr(t, "type_name", None)
        if tn == "feudal_age":
            return True
    return False


def _type_names(player):
    names = []
    for u in list(getattr(player, "units", []) or []):
        if isinstance(u, BuildingSite):
            t = getattr(u, "type", None)
            names.append(
                getattr(t, "__name__", None) or getattr(t, "type_name", None) or "site"
            )
        else:
            names.append(getattr(u, "type_name", "?"))
    return names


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

mill_at = None
feudal_at = None
game_limit_ms = 12 * 60 * 1000
ticks = int(game_limit_ms / VIRTUAL_TIME_INTERVAL)
millish = ("mill", "frank_mill")
for _ in range(ticks):
    world.update()
    for c in comps:
        names = _type_names(c)
        if mill_at is None and any(n in millish or n == "farm" for n in names):
            mill_at = world.time
    if feudal_at is None and any(_has_or_researching_feudal(c) for c in comps):
        feudal_at = world.time
    if mill_at is not None and feudal_at is not None:
        break

print(f"ticks={ticks} end_world_time={world.time/1000:.1f}s")
print(f"mill_at={mill_at} ({None if mill_at is None else mill_at/1000})")
print(f"feudal_at={feudal_at} ({None if feudal_at is None else feudal_at/1000})")
print(f"VIRTUAL_TIME_INTERVAL={VIRTUAL_TIME_INTERVAL} ticks*interval={ticks*VIRTUAL_TIME_INTERVAL/1000}s")
