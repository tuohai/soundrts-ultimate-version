"""crazyMod: which plane does each candidate use, and what threat?

For each candidate strike unit, print:
  * its plane (airground_type)
  * the route it would take to the hidden base
  * the enemy menace along that route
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

from soundrts.worldunit import Soldier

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
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    if world.time < next_report:
        continue
    next_report += 120000
    cands = robot._hidden_enemy_strike_units()
    targets = robot._hidden_enemy_attack_targets()
    if not cands or not targets:
        continue
    tp = targets[0].place
    print(f"t={world.time/1000:>6.0f}s candidates={len(cands)} "
          f"targets={[t.type_name for t in targets]}")
    by_type = {}
    for u in cands:
        by_type.setdefault(u.type_name, []).append(u)
    for tn, us in sorted(by_type.items()):
        plane = getattr(us[0], "airground_type", None) or "ground"
        force = sum(int(getattr(u, "menace", 0) or 0) for u in us)
        try:
            path = robot._unit_path(us[0], tp, places=True) or []
        except Exception:
            path = []
        threat = 0
        for p in path:
            m = int(robot._enemy_menace.get(p, 0) or 0)
            threat = max(threat, m)
        print(f"    {tn:18s} n={len(us):3d} plane={plane:6s} force={force:7d} "
              f"route_threat={threat:7d} "
              f"route={[getattr(x,'name',None) for x in path][:8]}")
    inv = [u for u in zerg.units if u.is_a_building and u.type_name in INVISIBLE]
    if not inv:
        print(f"WON t={world.time/1000:.1f}s")
        break
