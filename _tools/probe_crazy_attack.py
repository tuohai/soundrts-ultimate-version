"""crazyMod: after detecting the invisible hatchery, does the robot AI attack it?

Tracks the invisible building's presence in the robot's perception and the
robot's attack orders over time.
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
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 42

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


def in_perception(b):
    return b in robot.perception


def in_memory(b):
    return b in robot.memory


def attacking_invisible():
    """Robot units whose current order targets an invisible Zerg building."""
    hits = []
    for u in robot.units:
        for o in getattr(u, "orders", ()) or ():
            tgt = getattr(o, "target", None)
            if tgt is None:
                continue
            if getattr(tgt, "is_a_building", False) and \
                    getattr(tgt, "type_name", "") in INVISIBLE:
                hits.append((u.type_name, tgt.type_name))
                break
    return hits


next_report = 0
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t < next_report:
        continue
    next_report += 60000
    inv = invis_buildings()
    perc = [b for b in inv if in_perception(b)]
    mem = [b for b in inv if in_memory(b)]
    att = attacking_invisible()
    print(
        f"t={t/1000:>6.0f} inv={len(inv):>2} inPercep={len(perc):>2} "
        f"inMem={len(mem):>2} attacking={len(att):>2} "
        f"det={len(robot.detected_units):>2} "
        f"detUnits={len(robot._sweep_detector_units()):>2} "
        f"sweep={str(robot._sweeping_for_hidden_enemy()):>5} "
        f"hp={[b.hp for b in inv]}"
    )

print()
print("invisible left:", [(b.type_name, b.hp) for b in invis_buildings()])
print("zerg total units:", len(zerg.units))
