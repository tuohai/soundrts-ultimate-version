"""crazyMod: skip defense towers entirely so their gold buys units.

Variant B of the notower probe: instead of returning False (which stalls
the get line), return True so the line advances and the tower is never
built - the gold stays available for the next unit token.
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
MODE = sys.argv[3] if len(sys.argv) > 3 else "skip"   # skip | none

INVISIBLE = ("couveuse", "pouponniere", "termitiere", "laboratoire_larvaire",
             "fertiliseur_transgenetique")

from soundrts.worldunit import Soldier

if MODE == "skip":
    _orig_get = Computer._get

    def _patched_get(self, nb, types):
        if isinstance(types, str):
            types = [types]
        elif not isinstance(types, (list, tuple)):
            types = [types]
        for t in types:
            name = t if isinstance(t, str) else getattr(t, "__name__", None)
            if not name:
                continue
            cls = rules.unit_class(name)
            if cls is None or not getattr(cls, "is_a_building", False):
                continue
            if getattr(cls, "can_train", None) or getattr(cls, "can_research", None):
                continue
            # pure defense (tour_laser / tour_radar / tour_magnetique)
            return True
        return _orig_get(self, nb, types)

    Computer._get = _patched_get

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

first_detect = None
killed_at = None
peak_army = 0
next_report = 0
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    inv = [u for u in zerg.units if u.is_a_building and u.type_name in INVISIBLE]
    if inv and any(h in robot.detected_units for h in inv):
        if first_detect is None:
            first_detect = t
    if first_detect is not None and not inv:
        killed_at = t
        break
    army = [u for u in robot.units
            if isinstance(u, Soldier) and not u.is_a_building]
    peak_army = max(peak_army, len(army))
    if t >= next_report:
        next_report += 240000
        print(f"  t={t/1000:>5.0f}s gold={robot.resources[0]:>8} army={len(army):>3} "
              f"{dict(Counter(u.type_name for u in army))} "
              f"line={robot._line_nb} '{robot._plan[robot._line_nb]}'")

army = [u for u in robot.units
        if isinstance(u, Soldier) and not u.is_a_building]
inv_left = [(u.type_name, u.hp) for u in zerg.units
            if u.is_a_building and u.type_name in INVISIBLE]
print(f"mode={MODE} seed={SEED} "
      f"detect_s={(first_detect/1000) if first_detect else None} "
      f"killed_s={(killed_at/1000) if killed_at else None} "
      f"invisible_left={inv_left} robot_army={len(army)} peak_army={peak_army} "
      f"gold={robot.resources[0]} units={dict(Counter(u.type_name for u in robot.units))}")
