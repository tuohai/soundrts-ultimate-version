"""crazyMod z5: when is the ``accelerateur_de_particules`` build order issued?

The requirement chain of ``get 28 canon_plasma`` needs
``accelerateur_de_particules``.  Without the backfill the AI only asks for
it when the plan reaches that token; with the backfill it asks for it as
soon as the *current* line needs it.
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
sys.argv = [saved[0]]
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
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 30
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 42
MODE = sys.argv[3] if len(sys.argv) > 3 else "both"

if MODE == "base":
    Computer._fallback_train_army_when_plan_stalled = lambda self: False
    Computer._ensure_missing_requirement_buildings = lambda self: False
elif MODE == "fallback":
    Computer._ensure_missing_requirement_buildings = lambda self: False

WATCH = "accelerateur_de_particules"

events = {"build_order": None, "backfill_request": None}

_orig_get = Computer._get


def traced_get(self, nb, types):
    names = [types] if isinstance(types, str) else list(types or ())
    for n in names:
        if n == WATCH and events["build_order"] is None:
            events["build_order"] = self.world.time
    return _orig_get(self, nb, types)


Computer._get = traced_get

_orig_bf = Computer._ensure_missing_requirement_buildings


def traced_bf(self):
    r = _orig_bf(self)
    if r and events["backfill_request"] is None:
        events["backfill_request"] = self.world.time
    return r


Computer._ensure_missing_requirement_buildings = traced_bf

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
robot = next(
    p for p in world.players
    if getattr(p, "AI_type", None) == "intermediate"
    and p.faction == "robotique"
)

for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    if events["build_order"] is not None:
        break

print(f"mode={MODE} seed={SEED}")
print(f"  build order issued at {events['build_order'] // 1000 if events['build_order'] else '-'}s")
print(f"  backfill request at {events['backfill_request'] // 1000 if events['backfill_request'] else '-'}s")
