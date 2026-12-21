"""crazyMod: why does the robot AI not finish the invisible Zerg base?

Reports, over time: the hidden-enemy sweep trigger state, the number of
visible vs invisible enemy buildings, and where the detectors actually are.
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


def zerg_buildings():
    return [u for u in zerg.units if u.is_a_building]


def invisible_left():
    return [u for u in zerg_buildings() if u.type_name in INVISIBLE]


def visible_left():
    return [u for u in zerg_buildings() if u.type_name not in INVISIBLE]


def perceived_bldgs():
    out = []
    for o in robot.perception:
        if not getattr(o, "is_a_building", False):
            continue
        try:
            if not robot.is_an_enemy(o):
                continue
        except Exception:
            continue
        out.append(o)
    return out


print(f"{'t(s)':>7} {'zBld':>5} {'vis':>4} {'invis':>6} {'percep':>7} "
      f"{'needs':>6} {'everSaw':>8} {'det':>4} {'sweep':>6} {'alive':>6} "
      f"{'aliveHost':>10} {'enemyAlive':>11}")

next_report = 0
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t < next_report:
        continue
    next_report += 60000

    det = robot._sweep_detector_units()
    # How many of the AI's own units are still alive & hostile?
    alive_hostiles = len(robot._hostile_players_still_alive())
    print(
        f"{t/1000:>7.0f} {len(zerg_buildings()):>5} {len(visible_left()):>4} "
        f"{len(invisible_left()):>6} {len(perceived_bldgs()):>7} "
        f"{str(robot._hidden_enemy_needs_sweep()):>6} "
        f"{str(getattr(robot, '_ever_saw_enemy', False)):>8} "
        f"{len([u for u in robot.units if getattr(u, 'is_a_detector', False)]):>4} "
        f"{str(robot._sweeping_for_hidden_enemy()):>6} {len(det):>6} "
        f"{str(robot._hostile_players_still_alive()):>10} {alive_hostiles:>11}"
    )

print()
print("zerg buildings left:", [(u.type_name, u.hp) for u in zerg_buildings()])
print("robot units:", len(robot.units))
