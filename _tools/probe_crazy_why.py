"""crazyMod: decisive measurement of WHY the army never reaches the hatchery."""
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
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 12
SEED = int(sys.argv[2]) if len(sys.argv) else 42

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
    p for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]
robot = next(c for c in comps if c.faction == "robotique")
zerg = next(c for c in comps if c.faction == "vermine")

INVISIBLE = ("couveuse", "pouponniere", "termitiere", "laboratoire_larvaire",
             "fertiliseur_transgenetique")

print(f"robot._attack_ratio = {robot._attack_ratio}")
print(f"robot.AI_type = {robot.AI_type}")
next_report = 0
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t < next_report:
        continue
    next_report += 30000
    notes = robot._hidden_building_notes_alive()
    if not notes:
        continue
    B = notes[0]
    bp = B.place
    fighters = list(robot._idle_fighters)
    all_sold = [u for u in robot.units
                if not getattr(u, "is_a_building", False)
                and getattr(u, "speed", 0) > 0]
    menace_sum = sum(getattr(u, "menace", 0) for u in fighters)
    em = robot.enemy_menace(bp)
    powerful = robot._is_powerful_enough(fighters, bp)
    should = robot._units_should_attack(fighters, bp)
    # closest robot unit to the hatchery
    best = None
    bestd = None
    for u in robot.units:
        up = getattr(u, "place", None)
        if up is None:
            continue
        d = int(((up.x - bp.x) ** 2 + (up.y - bp.y) ** 2) ** 0.5)
        if bestd is None or d < bestd:
            bestd = d
            best = u
    det_on = [u.type_name for u in robot._sweep_detector_units()
              if getattr(u, "place", None) is bp]
    ordered = sum(
        1 for u in robot.units
        if any(getattr(o, "target", None) is bp for o in u.orders)
    )
    print(f"t={t/1000:>6.0f} hp={B.hp:<7} perc={B in robot.perception} "
          f"| idleF={len(fighters):<3} menace={menace_sum:<8} "
          f"enemyMenace={em:<8} powerful={str(powerful):<5} should={str(should):<5} "
          f"closest={best.type_name if best else None}@{bestd} "
          f"detOnSq={det_on} orderedTo={ordered} soldiers={len(all_sold)}")
    sys.stdout.flush()
