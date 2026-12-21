"""crazyMod: detailed profile of the layer-off run (which wins).

Measures: army size / menace over time, where units die, which route the
army takes (ground through 1,1 vs air), and the final kill.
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
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 30
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 42
LAYER = sys.argv[3] if len(sys.argv) > 3 else "off"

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

INVISIBLE = ("couveuse", "pouponniere", "termitiere", "laboratoire_larvaire",
             "fertiliseur_transgenetique")

next_report = 0
peak = 0
prev = {u.id: u for u in robot.units
        if isinstance(u, Soldier) and not u.is_a_building}
death_place = Counter()
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    cur = {u.id: u for u in robot.units
           if isinstance(u, Soldier) and not u.is_a_building}
    for uid, u in prev.items():
        if uid not in cur:
            death_place[getattr(u, "last_place_name", None) or "??"] += 1
    prev = cur
    if world.time >= next_report:
        next_report += 120000
        arm = [u for u in robot.units if isinstance(u, Soldier) and not u.is_a_building]
        msum = sum(int(getattr(u, "menace", 0) or 0) for u in arm)
        comp = Counter(u.type_name for u in arm)
        at = Counter(getattr(u.place, "name", None) for u in arm)
        print(f"t={world.time/1000:>6.0f}s n={len(arm):3d} menace={msum:7d} "
              f"comp={dict(comp)} at={dict(at)} "
              f"gold={robot.resources[0]}")
        peak = max(peak, len(arm))
    inv = [u for u in zerg.units if u.is_a_building and u.type_name in INVISIBLE]
    if inv and not any(h in robot.detected_units for h in inv) and len(inv) == 0:
        print(f"t={world.time/1000:.0f}s ALL INVISIBLE DESTROYED")
        break

inv_left = [(u.type_name, u.hp) for u in zerg.units
            if u.is_a_building and u.type_name in INVISIBLE]
arm = [u for u in robot.units if isinstance(u, Soldier) and not u.is_a_building]
print(f"layer={LAYER} seed={SEED} peak_army={peak} final_army={len(arm)} "
      f"invisible_left={inv_left} gold={robot.resources[0]}")
print(f"  final comp={dict(Counter(u.type_name for u in arm))}")
print(f"  death_places={dict(death_place)}")
