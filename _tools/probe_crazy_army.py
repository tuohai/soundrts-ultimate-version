"""crazyMod: why does the army not destroy the known hidden building?"""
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
    from soundrts.definitions import VIRTUAL_TIME_INTERVAL
    from soundrts.lib.nofloat import PRECISION as P
    from soundrts.lib.resource import res
    from soundrts.world import World
    from soundrts.worldclient import DummyClient
    from soundrts.worldplayercomputer import Computer
sys.argv = saved

config.mods = "crazyMod9beta10"
res.set_mods("crazyMod9beta10")
res.load_rules_and_ai()

MAP = ROOT / "mods" / "crazyMod9beta10" / "multi" / "z5.txt"
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 25
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 7

world = World([], SEED)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * P)
world._build_map()
clients = []
for i, fac in enumerate(["vermine", "robotique"], start=1):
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
robot = next(c for c in comps if c.faction == "robotique")
zerg = next(c for c in comps if c.faction == "vermine")

INVISIBLE = ("couveuse", "pouponniere", "termitiere", "laboratoire_larvaire",
             "fertiliseur_transgenetique")


def invis_buildings():
    return [u for u in zerg.units
            if u.is_a_building and u.type_name in INVISIBLE]


def fighters_near(place, radius=6000):
    """Robot fighting units standing on / near the hidden building."""
    if place is None:
        return []
    out = []
    for u in robot.units:
        if not getattr(u, "is_a_unit", False):
            continue
        p = getattr(u, "place", None)
        if p is None:
            continue
        d = (p.x - place.x) ** 2 + (p.y - place.y) ** 2
        if d <= radius * radius:
            out.append((u.type_name, d))
    return out


print(f"{'t(s)':>7} {'inv':>4} {'notes':>6} {'atkPlc':>7} {'near':>5} "
      f"{'armyAt':>7} {'idleF':>6} {'det':>4} {'hp':>10}")

next_report = 0
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t < next_report:
        continue
    next_report += 30000
    inv = invis_buildings()
    notes = robot._hidden_building_notes_alive()
    atk = robot._hidden_enemy_attack_places()
    place = atk[0] if atk else None
    near = fighters_near(place)
    idle = len(robot._idle_fighters)
    print(
        f"{t/1000:>7.0f} {len(inv):>4} {len(notes):>6} {len(atk):>7} "
        f"{len(near):>5} {str(len(near)):>7} {idle:>6} "
        f"{len(robot.detected_units):>4} {str([b.hp for b in inv]):>10}"
    )

print()
print("invisible left:", [(b.type_name, b.hp) for b in invis_buildings()])
print("zerg total units:", len(zerg.units))
print("robot units:", len(robot.units))
