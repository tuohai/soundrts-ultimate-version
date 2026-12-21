"""crazyMod: the hidden-building strike force vs. the defenders.

Shows, over time:
  * the robotique combat units and their total menace
  * the Zerg defenders around the hatchery square
  * how many attackers are alive at once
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
    from soundrts.worldunit import Soldier
sys.argv = saved

config.mods = "crazyMod9beta10"
res.set_mods("crazyMod9beta10")
res.load_rules_and_ai()

MAP = ROOT / "mods" / "crazyMod9beta10" / "multi" / "z5.txt"
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 20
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

next_report = 0
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t < next_report:
        continue
    next_report += 60000
    notes = robot._hidden_building_notes_alive()
    if not notes:
        continue
    B = notes[0]
    attackers = [u for u in robot.units
                 if u.orders and getattr(u.orders[0], "target", None) is B]
    combat = [u for u in robot.units
              if isinstance(u, Soldier) and not getattr(u, "is_a_building", False)
              and (getattr(u, "mdg", 0) or getattr(u, "rdg", 0))]
    # Zerg defenders: enemy units near the hatchery
    zdef = []
    for u in zerg.units:
        if getattr(u, "is_a_building", False):
            continue
        d = ((u.x - B.x) ** 2 + (u.y - B.y) ** 2) ** 0.5
        if d < 25000:
            zdef.append((u.type_name, round(d), getattr(u, "menace", 0)))
    print(f"=== t={t/1000:.0f}s hatch hp={B.hp} "
          f"attackers={len(attackers)} "
          f"combat_total={len(combat)} combat_menace="
          f"{sum(getattr(u,'menace',0) for u in combat)} "
          f"zerg_defenders={len(zdef)} "
          f"zerg_menace={sum(m for _,_,m in zdef)}")
    print(f"    attackers: {[(u.type_name, getattr(u.place,'id',None), u.hp) for u in attackers[:6]]}")
    print(f"    defenders: {zdef[:8]}")
