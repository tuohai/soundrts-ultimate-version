"""crazyMod: catch the exact moment a robot unit disappears (seed 42)

Patch Creature.die and Creature.delete to log who removes the unit and
with what attacker / hp.
"""
from __future__ import annotations

import os
import sys
import traceback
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
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 10
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 42

from soundrts.worldunit.worldcreature import Creature

robot_ref = {}
log = []

_orig_die = Creature.die


def _patched_die(self, attacker=None, notify_death=True):
    p = getattr(self, "player", None)
    if p is robot_ref.get("robot") and getattr(self, "type_name", "") == "tireur_magnetique":
        log.append((robot_ref["world"].time, "die", self.id, self.hp,
                    getattr(self.place, "name", None),
                    getattr(attacker, "type_name", None),
                    getattr(getattr(attacker, "player", None), "faction", None)))
    return _orig_die(self, attacker=attacker, notify_death=notify_death)


Creature.die = _patched_die

_orig_delete = Creature.delete


def _patched_delete(self):
    p = getattr(self, "player", None)
    if p is robot_ref.get("robot") and getattr(self, "type_name", "") == "tireur_magnetique":
        log.append((robot_ref["world"].time, "delete", self.id, self.hp,
                    getattr(self.place, "name", None), None, None))
        log.append(("TRACE", "".join(traceback.format_stack()[-12:]),))
    return _orig_delete(self)


Creature.delete = _patched_delete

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
robot_ref["robot"] = robot
robot_ref["world"] = world

for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()

print("=== kill log ===")
for e in log[:40]:
    if e[0] == "TRACE":
        print("  TRACE:")
        for ln in e[1].splitlines():
            print("    " + ln)
    else:
        print(f"  t={e[0]/1000:.1f}s {e[1]} id={e[2]} hp={e[3]} place={e[4]} "
              f"attacker={e[5]} from={e[6]}")
print("kinds:", Counter(e[1] for e in log if e[0] != "TRACE"))
