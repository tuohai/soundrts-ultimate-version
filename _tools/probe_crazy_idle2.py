"""crazyMod z5: measure how much time the ROBOT's workers spend idle.

An idle worker = no orders at all.  On z5 the map has finite deposits
("goldmines 100 a1 c1" / "woods 100 a1 c1"), so once they are mined out the
AI has nothing to gather.  This probe measures the idle-worker count over
time so we can tell how much of the game the AI economy is dead.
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
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 20
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 5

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
robot = next(
    p for p in world.players
    if getattr(p, "AI_type", None) == "intermediate"
    and p.faction == "robotique"
)

from soundrts.worldunit import Soldier

INVISIBLE = ("couveuse", "pouponniere", "termitiere", "laboratoire_larvaire",
             "fertiliseur_transgenetique")

idle_samples = []
n_samples = 0
next_report = 0
killed_at = None
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    workers = list(getattr(robot, "_workers", ()) or ())
    idle = [w for w in workers if not getattr(w, "orders", None)]
    if workers:
        idle_samples.append(len(idle))
        n_samples += 1
    inv = [u for u in robot.units if u.is_a_building]
    zerg_inv = None
    for p in world.players:
        if getattr(p, "faction", "") == "vermine":
            zerg_inv = [
                u for u in p.units
                if u.is_a_building and u.type_name in INVISIBLE
            ]
    if zerg_inv is not None and not zerg_inv:
        killed_at = world.time
        break
    if world.time < next_report:
        continue
    next_report += 60000
    resv = robot.resources or ()
    ok_dep = len(robot._known_ok_deposits())
    print(f"t={world.time/1000:>6.0f}s idle={len(idle):<3}/{len(workers):<3} "
          f"known_deposits={ok_dep} gold={resv[0]:<9} wood={resv[1]:<9} "
          f"line={robot._line_nb}")

if idle_samples:
    avg = sum(idle_samples) / len(idle_samples)
    print(f"\nIDLE WORKERS: avg={avg:.1f}  "
          f"max={max(idle_samples)}  samples={n_samples}")
    # how many consecutive samples at the end were fully idle
    tail = 0
    for v in reversed(idle_samples):
        if v > 0:
            tail += 1
        else:
            break
    print(f"samples with >=1 idle worker at the tail: {tail}")
print("killed_s:", (killed_at / 1000) if killed_at else None)
