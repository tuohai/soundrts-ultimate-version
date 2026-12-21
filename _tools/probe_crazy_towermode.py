"""crazyMod: compare "skip tower token" vs "defer tower token".

The two implementations differ in what happens to the ``get`` line:
  * skip  -> the token is dropped, the line COMPLETES, the plan moves on
  * defer -> the token is dropped, the line does NOT complete, the plan
             stays on it (the watchdog eventually forces it forward)

Both stop the AI from spending gold on ``tour_laser``, but they change
*when* the AI reaches its unit-producing lines, which changes the whole
match.  This probe measures the outcome of each.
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
MODE = sys.argv[3] if len(sys.argv) > 3 else "skip"   # skip | defer | off

from soundrts.worldunit import Soldier

if MODE == "off":
    Computer._defense_building_deferred_for_need = lambda self, name: False

_orig = Computer.get


def _patched_get(self, nb, type):
    """A pure-defense building costs gold; skip it when the army is weak."""
    name = type if isinstance(type, str) else getattr(type, "__name__", None)
    if name and self._is_pure_defense_building_type(name):
        if self._defense_building_deferred_for_need(name):
            if MODE == "defer":
                return False   # line does not complete
            return True        # line completes
    return _orig(self, nb, type)


Computer.get = _patched_get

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
lines = Counter()
next_report = 0
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    lines[robot._line_nb] += 1
    arm = [u for u in robot.units if isinstance(u, Soldier) and not u.is_a_building]
    peak = max(peak, len(arm))
    if world.time >= next_report:
        next_report += 180000
        print(f"  t={world.time/1000:>6.0f}s army={len(arm):3d} "
              f"line={robot._line_nb} '{robot._plan[robot._line_nb]}' "
              f"gold={robot.resources[0]}")
    inv = [u for u in zerg.units if u.is_a_building and u.type_name in INVISIBLE]
    if not inv:
        killed_at = world.time
        break

inv_left = [(u.type_name, u.hp) for u in zerg.units
            if u.is_a_building and u.type_name in INVISIBLE]
arm = [u for u in robot.units if isinstance(u, Soldier) and not u.is_a_building]
comp = Counter(u.type_name for u in robot.units)
print(f"RESULT mode={MODE} seed={SEED} "
      f"killed_s={(killed_at/1000) if killed_at else None} peak={peak} "
      f"final_army={len(arm)} left={inv_left} gold={robot.resources[0]}")
print(f"  towers={comp.get('tour_laser',0)} detectors={comp.get('capteur_mobile',0)} "
      f"units={ {k: v for k, v in comp.items() if not k.startswith(('house','geek'))} }")
print(f"  top_lines={lines.most_common(5)}")
