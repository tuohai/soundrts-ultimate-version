"""crazyMod: measure menace numbers for the strike-group threshold design.

Prints:
  * enemy_menace per square (technique army at 1,2)
  * menace of each robot unit type
  * robot army composition over time in the stock (layer on) run
"""
from __future__ import annotations

import os
import sys
import warnings
from collections import Counter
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
    from soundrts.definitions import VIRTUAL_TIME_INTERVAL, rules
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
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 42
LAYER = sys.argv[3] if len(sys.argv) > 3 else "on"

from soundrts.worldunit import Soldier

if LAYER == "off":
    Computer._maintain_hidden_enemy_sweep = lambda self: False
    Computer._order_attack_hidden_buildings = lambda self, units: 0
    Computer._hidden_enemy_strike_units = lambda self: []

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

third = next(p for p in world.players if getattr(p, "faction", None) == "technique")
print("=== technique army menace ===")
tot = 0
for t in Counter(u.type_name for u in third.units).items():
    u = next(x for x in third.units if x.type_name == t[0])
    print(f"  {t[0]:12s} x{t[1]:3d} menace={u.menace} hp={u.hp}")
    tot += u.menace * t[1]
print(f"  TOTAL menace={tot}")

print("=== robot unit menace ===")
seen = set()
for u in robot.units:
    if u.type_name in seen or u.is_a_building:
        continue
    seen.add(u.type_name)
    print(f"  {u.type_name:16s} menace={getattr(u,'menace','?')} "
          f"hp={u.hp} mdg={getattr(u,'mdg',0)} rdg={getattr(u,'rdg',0)} "
          f"air={getattr(u,'airground_type',None)}")

next_report = 0
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    if world.time < next_report:
        continue
    next_report += 60000
    arm = [u for u in robot.units if isinstance(u, Soldier) and not u.is_a_building]
    comp = Counter(u.type_name for u in arm)
    msum = sum(getattr(u, "menace", 0) for u in arm)
    print(f"t={world.time/1000:>5.0f}s army={len(arm)} menace_sum={msum} "
          f"comp={dict(comp)}")
    print(f"    enemy_menace={ {getattr(p,'name',None): m for p, m in robot._enemy_menace.items()} }")
