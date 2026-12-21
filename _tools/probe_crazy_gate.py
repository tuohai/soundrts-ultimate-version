"""crazyMod: measure the strike-group force vs. the threat on the route.

Logs, every tick, the force that *would* be committed against the hidden
base and the enemy menace along the ground route to it.  Used to pick the
minimum-force threshold.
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

INVISIBLE = ("couveuse", "pouponniere", "termitiere", "laboratoire_larvaire",
             "fertiliseur_transgenetique")

# Log every commit attempt.
_orig = Computer._order_attack_hidden_buildings


def _logged(self, units):
    targets = self._hidden_enemy_attack_targets()
    if targets:
        fm = sum(int(getattr(u, "menace", 0) or 0) for u in units)
        # threat along the ground route
        threat = 0
        route = []
        for t in targets[:1]:
            path = self._unit_path(units[0], getattr(t, "place", None), places=True) if units else None
            if path:
                route = [getattr(p, "name", None) for p in path]
                for p in path:
                    m = self._enemy_menace.get(p, 0)
                    threat = max(threat, m)
        print(f"COMMIT t={self.world.time/1000:>7.1f}s n={len(units):3d} "
              f"force_menace={fm:7d} route_threat={threat:7d} route={route}")
    return _orig(self, units)


Computer._order_attack_hidden_buildings = _logged

for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    inv = [u for u in zerg.units if u.is_a_building and u.type_name in INVISIBLE]
    if not inv:
        print(f"WON t={world.time/1000:.1f}s")
        break
