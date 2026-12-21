"""crazyMod: why is the detector so late to find the hatchery?"""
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
    from soundrts.lib.nofloat import PRECISION as P, square_of_distance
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


def hatcheries():
    return [u for u in zerg.units
            if u.is_a_building and u.type_name in INVISIBLE]


print(f"{'t(s)':>7} {'detN':>5} {'sweep':>6} {'hatch':>6} {'minDist':>10} "
      f"{'everSaw':>8} {'zStart':>8} {'targets':>8}")

next_report = 0
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t < next_report:
        continue
    next_report += 60000
    dets = robot._sweep_detector_units()
    h = hatcheries()
    md = None
    for d in dets:
        for x in h:
            dist = square_of_distance(d.x, d.y, x.x, x.y)
            if md is None or dist < md:
                md = dist
    # Where is the enemy start?
    enemy_start = None
    for sq in world.starting_squares:
        s = world.grid.get(sq)
        if s is None:
            continue
        if any(x.place is s for x in h):
            enemy_start = sq
    print(
        f"{t/1000:>7.0f} {len(dets):>5} "
        f"{str(robot._sweeping_for_hidden_enemy()):>6} {len(h):>6} "
        f"{f'{md:.0f}' if md is not None else '---':>10} "
        f"{str(getattr(robot, '_ever_saw_enemy', False)):>8} "
        f"{str(enemy_start):>8} {len(robot._hidden_enemy_sweep_targets()):>8}"
    )

print()
print("invisible left:", [(b.type_name, b.hp) for b in hatcheries()])
