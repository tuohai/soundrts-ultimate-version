"""crazyMod: why do the 6 detectors still die?

Hooks Creature.die for the robot's ``capteur_mobile`` and prints where
they were and who killed them.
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
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 15
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 42

from soundrts.worldunit.worldcreature import Creature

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

_orig_die = Creature.die
log = []


def _patched_die(self, attacker=None, notify_death=True):
    if (
        getattr(self, "type_name", None) == "capteur_mobile"
        and getattr(self, "player", None) is robot
    ):
        o = self.orders[0] if self.orders else None
        log.append((
            world.time / 1000,
            getattr(self.place, "name", None),
            self.hp,
            getattr(attacker, "type_name", None),
            getattr(getattr(attacker, "player", None), "faction", None),
            getattr(o, "keyword", None),
            getattr(getattr(o, "target", None), "id", None),
        ))
    return _orig_die(self, attacker=attacker, notify_death=notify_death)


Creature.die = _patched_die

for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()

print("=== detector deaths ===")
for e in log:
    print(f"  t={e[0]:>7.1f}s place={e[1]} hp={e[2]} killed_by={e[3]}({e[4]}) "
          f"order={e[5]} target={e[6]}")
print(f"total deaths: {len(log)}")
