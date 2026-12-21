# -*- coding: utf-8 -*-
"""Probe jl1 dark age: worker allocation, exploring workers, food, buildings."""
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
from soundrts.worldplayercomputer import Computer
from soundrts.worldunit import BuildingSite

MAP = ROOT / "mods" / "aoe2" / "multi" / "jl1.txt"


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


def _kw(u):
    orders = getattr(u, "orders", None) or ()
    if not orders:
        return "-"
    return getattr(orders[0], "keyword", "?")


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

feudal_at = None
game_limit_ms = 12 * 60 * 1000
ticks = int(game_limit_ms / VIRTUAL_TIME_INTERVAL)
next_report = 0
for _ in range(ticks):
    world.update()
    if world.time >= next_report:
        next_report += 60 * 1000
        for ci, c in enumerate(comps):
            workers = [u for u in c.units if getattr(u, "type_name", "") in
                       ("peasant", "french_villager", "briton_villager")]
            by_kw = {}
            for w in workers:
                by_kw[_kw(w)] = by_kw.get(_kw(w), 0) + 1
            names = _type_names(c)
            farms = sum(1 for n in names if n == "farm")
            mills = sum(1 for n in names if n in ("mill", "frank_mill"))
            food = c.resources[2] // PRECISION if len(c.resources) > 2 else 0
            wood = c.resources[1] // PRECISION if len(c.resources) > 1 else 0
            print(
                f"t={world.time/1000:7.1f}s ai{ci} {c.faction:9s} "
                f"w={len(workers)} {by_kw} farms={farms} mills={mills} "
                f"food={food} wood={wood} up={getattr(c,'upgrades',None)}",
                flush=True,
            )
    if feudal_at is None:
        for c in comps:
            if "feudal_age" in (getattr(c, "upgrades", None) or []):
                feudal_at = world.time
    if feudal_at is not None:
        break

print("feudal_at =", None if feudal_at is None else feudal_at / 1000)
