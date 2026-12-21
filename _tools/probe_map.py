# -*- coding: utf-8 -*-
"""Generic AoE2 map probe: per-AI economy/military timeline.

Usage: python probe_map.py <map-name> [minutes]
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
from soundrts.worldunit import Soldier

MAP_NAME = sys.argv[1] if len(sys.argv) > 1 else "jl3"
LIMIT_MIN = int(sys.argv[2]) if len(sys.argv) > 2 else 20
MAP = ROOT / "mods" / "aoe2" / "multi" / f"{MAP_NAME}.txt"

FACTIONS = ["britons", "franks", "mongols"]

world = World([], 42)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * PRECISION)
world._build_map()

clients = []
for i, faction in enumerate(FACTIONS):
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

MIL_BUILDINGS = (
    "barracks", "briton_barracks", "frank_barracks", "mongol_barracks",
    "archery_range", "briton_archery", "frank_archery", "mongol_archery",
    "stables", "briton_stable", "frank_stable", "mongol_stable",
)


def army_of(c):
    return sum(1 for u in c.units if isinstance(u, Soldier))


def attacking_of(c):
    n = 0
    for u in c.units:
        if not isinstance(u, Soldier):
            continue
        for o in (getattr(u, "orders", None) or ()):
            if getattr(o, "keyword", None) in ("attack", "move", "goto"):
                n += 1
                break
    return n


LIMIT = LIMIT_MIN * 60 * 1000
ticks = int(LIMIT / VIRTUAL_TIME_INTERVAL)
next_log = 0
first_mil = {}
first_army = {}
first_attack = {}
max_army = {}
for i in range(ticks):
    world.update()
    t = world.time
    for c in comps:
        names = {u.type_name for u in c.units}
        if c.faction not in first_mil and (names & set(MIL_BUILDINGS)):
            first_mil[c.faction] = t
        a = army_of(c)
        max_army[c.faction] = max(max_army.get(c.faction, 0), a)
        if c.faction not in first_army and a >= 4:
            first_army[c.faction] = t
        at = attacking_of(c)
        if c.faction not in first_attack and at >= 4:
            first_attack[c.faction] = t
    if t >= next_log:
        next_log += 60 * 1000
        for c in comps:
            names = {u.type_name for u in c.units}
            farms = sum(1 for u in c.units if u.type_name == "farm")
            mills = sum(1 for u in c.units if u.type_name in ("mill", "frank_mill"))
            mils = len(names & set(MIL_BUILDINGS))
            r = c.resources
            print(
                f"t={t/1000:5.0f}s {c.faction:9s} mill={mills} farm={farms} milbld={mils} "
                f"army={army_of(c):2d} mov={attacking_of(c):2d} "
                f"g={r[0]//PRECISION:4d} wd={r[1]//PRECISION:4d} f={r[2]//PRECISION:4d} "
                f"up={','.join(c.upgrades) if c.upgrades else '-'}"
            )
        print()

print("=== FIRST EVENTS (seconds) ===")
for c in comps:
    f = c.faction
    print(
        f"{f:9s} mil_building={first_mil.get(f, None)} "
        f"army4={first_army.get(f, None)} attack4={first_attack.get(f, None)} "
        f"max_army={max_army.get(f, 0)} "
        f"final_up={','.join(c.upgrades)}"
    )
