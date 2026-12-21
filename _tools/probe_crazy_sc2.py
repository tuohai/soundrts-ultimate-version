"""crazyMod: trace the new StarCraft-style machinery.

Checks, every second:
  * is the invisible hatchery in robot.revealed_units?
  * is it in robot.perception / robot.memory?
  * does robot.get_object_by_id(hatchery.id) resolve?
  * does _order_attack_hidden_buildings issue orders?
  * what are the combat units doing?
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
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 6
SEED = int(sys.argv[2]) if len(sys.argv) else 42

# Count how many times the hidden-attack order is attempted and how it fails.
STATS = {"attempt": 0, "issued": 0, "no_target": 0, "not_reachable": 0,
         "impossible": 0, "exc": 0}
_orig_order = Computer._order_attack_hidden_buildings


def _order(self, units):
    STATS["attempt"] += 1
    tgts = self._hidden_enemy_attack_targets()
    if not tgts:
        STATS["no_target"] += 1
        return 0
    before = len(units)
    n = _orig_order(self, units)
    STATS["issued"] += n
    if n == 0 and before:
        # figure out why
        for t in tgts:
            ok = [u for u in units if self._unit_can_reach(u, getattr(t, "place", None))]
            if not ok:
                STATS["not_reachable"] += 1
    return n


Computer._order_attack_hidden_buildings = _order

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

next_report = 0
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t < next_report:
        continue
    next_report += 30000
    rev = getattr(robot, "revealed_units", set())
    notes = robot._hidden_building_notes_alive()
    print(f"=== t={t/1000:.0f}s revealed={len(rev)} notes={len(notes)} "
          f"idleF={len(list(robot._idle_fighters))} units={len(robot.units)}")
    for b in notes:
        resolved = robot.get_object_by_id(b.id)
        print(f"    {b.type_name} id={b.id} hp={b.hp} place={b.place.id} "
              f"perc={b in robot.perception} mem={b in robot.memory} "
              f"rev={b in rev} resolve={resolved is b} "
              f"det={b in robot.detected_units}")
    # What are combat units doing?
    shown = 0
    for u in robot.units:
        if getattr(u, "is_a_building", False):
            continue
        if not (getattr(u, "mdg", 0) or getattr(u, "rdg", 0)):
            continue
        o = u.orders[0] if u.orders else None
        print(f"      {u.type_name} id={u.id} place={getattr(u.place,'id',None)} "
              f"ord={getattr(o,'keyword',None)}"
              f"->{getattr(getattr(o,'target',None),'id',None)} "
              f"imp={getattr(o,'is_impossible',None)} "
              f"act={type(getattr(u,'action',None)).__name__}")
        shown += 1
        if shown >= 6:
            break

print()
print("STATS:", STATS)
