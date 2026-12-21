"""crazyMod: does NOT spending gold on defensive towers fix seed 42?

Experiment: refuse to build static-defense buildings (no can_train) while
the AI's live combat army is below a threshold.  Purely a probe - the
patch is a runtime monkeypatch, no source file is modified.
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
ARMY_MIN = int(sys.argv[3]) if len(sys.argv) > 3 else 8

INVISIBLE = ("couveuse", "pouponniere", "termitiere", "laboratoire_larvaire",
             "fertiliseur_transgenetique")

from soundrts.worldunit import Soldier

_orig_get = Computer._get


def _patched_get(self, nb, types):
    # Refuse pure-defense buildings while the AI has too small an army.
    if isinstance(types, str):
        types = [types]
    elif not isinstance(types, (list, tuple)):
        types = [types]
    for t in types:
        name = t if isinstance(t, str) else getattr(t, "__name__", None)
        if not name:
            continue
        cls = rules.unit_class(name)
        if cls is None:
            continue
        if not getattr(cls, "is_a_building", False):
            continue
        if getattr(cls, "can_train", None):     # produces units -> not pure defense
            continue
        if getattr(cls, "can_research", None):
            continue
        army = [u for u in getattr(self, "units", ()) or ()
                if isinstance(u, Soldier) and not u.is_a_building]
        if len(army) < ARMY_MIN:
            return False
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
inv_left = [(u.type_name, u.hp) for u in zerg.units
            if u.is_a_building and u.type_name in INVISIBLE]
print(f"patched army_min={ARMY_MIN} seed={SEED} "
      f"detect_s={(first_detect/1000) if first_detect else None} "
      f"killed_s={(killed_at/1000) if killed_at else None} "
      f"invisible_left={inv_left} robot_army={len(army)} gold={robot.resources[0]}")
