"""crazyMod: pick the strike-group force threshold.

Problem (measured): with the anti-invisibility layer ON, the robot AI
commits its 1-3 surviving units into the 120-unit ``technique`` army at
sq 1,2 (20 catapults, one shot = 14000 damage vs hp_max 10 units) and
loses them all -> the invisible base survives forever.

With the layer OFF the robot masses 30-147 units first and wins at
t=1382s.

Fix under test: a strike group must be strong enough before it is
committed (Blizzard's "TaskForce" rule).  This probe monkeypatches the
threshold into ``_order_attack_hidden_buildings`` and scans the
parameters.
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
RATIO = int(sys.argv[3]) if len(sys.argv) > 3 else 150
MIN_UNITS = int(sys.argv[4]) if len(sys.argv) > 4 else 12
GATE = sys.argv[5] if len(sys.argv) > 5 else "both"

from soundrts.worldunit import Soldier

_orig_order = Computer._order_attack_hidden_buildings
_orig_play = Computer._play_body


def _gate_ok(self, units, targets):
    """True when some plane's strike group is strong enough to commit."""
    if not units or not targets:
        return False
    planes = {}
    for u in units:
        plane = getattr(u, "airground_type", None) or "ground"
        planes.setdefault(plane, []).append(u)
    for plane, us in planes.items():
        if len(us) < MIN_UNITS:
            continue
        force = sum(int(getattr(u, "menace", 0) or 0) for u in us)
        need = 0
        for t in targets:
            tplace = getattr(t, "place", None)
            if tplace is None:
                continue
            threat = 0
            try:
                path = self._unit_path(us[0], tplace, places=True) or []
            except Exception:
                path = []
            for p in path:
                m = self._enemy_menace.get(p, 0)
                try:
                    m = int(m)
                except (TypeError, ValueError):
                    m = 0
                threat = max(threat, m)
            need = min(need or threat, threat) if need else threat
        if force >= need * RATIO // 100:
            return True
    return False


def _order(self, units):
    targets = self._hidden_enemy_attack_targets()
    if targets and not _gate_ok(self, units, targets):
        return 0
    return _orig_order(self, units)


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

INVISIBLE = ("couveuse", "pouponniere", "termitiere", "laboratoire_larvaire",
             "fertiliseur_transgenetique")

killed_at = None
peak = 0
commits = 0
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    arm = [u for u in robot.units if isinstance(u, Soldier) and not u.is_a_building]
    peak = max(peak, len(arm))
    inv = [u for u in zerg.units if u.is_a_building and u.type_name in INVISIBLE]
    if not inv:
        killed_at = world.time
        break

inv_left = [(u.type_name, u.hp) for u in zerg.units
            if u.is_a_building and u.type_name in INVISIBLE]
arm = [u for u in robot.units if isinstance(u, Soldier) and not u.is_a_building]
print(f"RESULT ratio={RATIO} min_units={MIN_UNITS} seed={SEED} "
      f"killed_s={(killed_at/1000) if killed_at else None} "
      f"peak_army={peak} final_army={len(arm)} invisible_left={inv_left} "
      f"gold={robot.resources[0]}")
print(f"  comp={dict(Counter(u.type_name for u in arm))}")
