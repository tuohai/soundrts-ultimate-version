"""crazyMod: with the reveal patch on, why do units on the hatchery square
not damage it?  (SC-style unit-bound attack order test)"""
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
    from soundrts.definitions import VIRTUAL_TIME_INTERVAL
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
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 20
SEED = int(sys.argv[2]) if len(sys.argv) else 42

_orig_upm = Computer._update_perception_and_memory


def _upm(self):
    rev = getattr(self, "_revealed_hidden_buildings", None)
    if rev:
        det = self.detected_units
        for b in list(rev):
            if getattr(b, "place", None) is not None and getattr(b, "hp", 0) > 0:
                det.add(b)
            else:
                rev.discard(b)
    _orig_upm(self)


Computer._update_perception_and_memory = _upm

_orig_remember = Computer._remember_detected_hidden_buildings


def _remember(self):
    _orig_remember(self)
    rev = getattr(self, "_revealed_hidden_buildings", None)
    if rev is None:
        rev = set()
        self._revealed_hidden_buildings = rev
    for b in self._detected_enemy_buildings():
        rev.add(b)


Computer._remember_detected_hidden_buildings = _remember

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
    t = world.time
    if t < next_report:
        continue
    next_report += 30000
    notes = robot._hidden_building_notes_alive()
    if not notes:
        continue
    B = notes[0]
    bp = B.place
    print(f"=== t={t/1000:.0f}s couveuse hp={B.hp} perc={B in robot.perception}")
    for u in robot.units:
        up = getattr(u, "place", None)
        if up is None or up is not bp:
            continue
        if getattr(u, "is_a_building", False):
            continue
        act = getattr(u, "action", None)
        an = type(act).__name__ if act is not None else "None"
        can = u.can_attack(B) if hasattr(u, "can_attack") else None
        mdg = getattr(u, "mdg", 0)
        rdg = getattr(u, "rdg", 0)
        rng = getattr(u, "rdg_range", 0)
        print(f"    {u.type_name:<20} act={an:<14} can_attack={can} "
              f"mdg={mdg} rdg={rdg} rdg_range={rng} "
              f"menace={getattr(u,'menace',0)} basic={getattr(u,'basic_skills',None)}")
