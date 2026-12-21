"""crazyMod: measure ground/air route threat vs. available force.

Purpose: pick a strike-group force threshold for
``_order_attack_hidden_buildings`` so the AI masses an army instead of
trickling one unit at a time into the 120-unit army at sq 1,2.

Logs for each route plane:
  * force   = sum of menace of the candidate strike units
  * threat  = sum / max of enemy_menace along the path to the hidden base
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


def _route_threat(unit, place):
    try:
        path = robot._unit_path(unit, place, places=True)
    except Exception:
        return 0, []
    if not path:
        return 0, []
    names = [getattr(p, "name", None) for p in path]
    vals = [robot._enemy_menace.get(p, 0) for p in path]
    return (sum(vals), max(vals)), names


next_report = 0
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    inv = [u for u in zerg.units if u.is_a_building and u.type_name in INVISIBLE]
    if not inv:
        print(f"WON t={world.time/1000:.1f}s")
        break
    if world.time < next_report:
        continue
    next_report += 60000
    cands = robot._hidden_enemy_strike_units()
    if not cands:
        continue
    tgt = robot._hidden_enemy_attack_targets()
    if not tgt:
        continue
    tplace = tgt[0].place
    air = [u for u in cands if getattr(u, "airground_type", None) == "air"]
    gnd = [u for u in cands if getattr(u, "airground_type", None) != "air"]
    gforce = sum(int(getattr(u, "menace", 0) or 0) for u in gnd)
    aforce = sum(int(getattr(u, "menace", 0) or 0) for u in air)
    gsum, gmax = (0, 0)
    anames = []
    if gnd:
        (gsum, gmax), _ = _route_threat(gnd[0], tplace)
    if air:
        (asum, amax), anames = _route_threat(air[0], tplace)
    else:
        asum = amax = 0
    print(f"t={world.time/1000:>6.0f}s gnd n={len(gnd):3d} force={gforce:7d} "
          f"threat_sum={gsum:7d} threat_max={gmax:7d} | "
          f"air n={len(air):2d} force={aforce:7d} threat_sum={asum:7d} "
          f"threat_max={amax:7d} air_route={anames}")
