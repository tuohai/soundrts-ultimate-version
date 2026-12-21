"""crazyMod: isolate which new AI behaviour causes a seed regression.

Runs a seed with one of the new behaviours disabled through an env var:

``PROBE_NO_REACHABLE_ASSIGN``  → the sweep assignment ignores reachability
                                  (the old "first free target" behaviour)
``PROBE_NO_AIR_PREFERENCE``    → the detector type ordering ignores the
                                  air-first preference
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
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 5

if os.environ.get("PROBE_NO_REACHABLE_ASSIGN"):
    def _old_assign(self, detector, targets):
        assignments = getattr(self, "_sweep_assignments", None)
        if assignments is None:
            assignments = {}
            self._sweep_assignments = assignments
        key = id(detector)
        current = assignments.get(key)
        if current is not None:
            for t in targets:
                if t is current:
                    return current
        if not targets:
            return None
        taken = {
            id(place)
            for other_key, place in assignments.items()
            if other_key != key
        }
        for candidate in targets:
            if id(candidate) not in taken:
                assignments[key] = candidate
                return candidate
        target = targets[0]
        assignments[key] = target
        return target

    Computer._sweep_assignment_for = _old_assign
    print("PROBE: reachable-assignment DISABLED")

if os.environ.get("PROBE_NO_AIR_PREFERENCE"):
    def _old_ordered(self):
        candidates = list(self._mobile_detector_candidates())

        def _key(item):
            name = item[0]
            is_air = 1 if self._detector_type_is_air(name) else 0
            return (-is_air, name)

        candidates.sort(key=_key)
        return candidates

    Computer._mobile_detector_candidates_ordered = _old_ordered
    print("PROBE: reachability-aware ordering DISABLED")

if os.environ.get("PROBE_NO_DEDICATED"):
    def _old_ensure(self):
        if self._sweep_detector_units():
            return True
        return False

    Computer._ensure_mobile_detector = _old_ensure
    print("PROBE: dedicated-detector requirement DISABLED")

from soundrts.worldunit import Soldier

INVISIBLE = ("couveuse", "pouponniere", "termitiere", "laboratoire_larvaire",
             "fertiliseur_transgenetique")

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

killed_at = None
peak = 0
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    arm = [u for u in robot.units if isinstance(u, Soldier) and not u.is_a_building]
    peak = max(peak, len(arm))
    inv = [u for u in zerg.units
           if u.is_a_building and u.type_name in INVISIBLE]
    if not inv:
        killed_at = world.time
        break

inv_left = [(u.type_name, u.hp) for u in zerg.units
            if u.is_a_building and u.type_name in INVISIBLE]
comp = Counter(u.type_name for u in robot.units)
print(f"seed={SEED:6d} {'PASS' if killed_at else 'FAIL'} "
      f"killed_s={(killed_at/1000) if killed_at else None} "
      f"peak_army={peak} towers={comp.get('tour_laser',0)} "
      f"left={inv_left}")
