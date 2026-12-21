"""crazyMod z5: when does the AI start the requirement-building chain?

The robot plan reaches ``get 28 canon_plasma``, whose requirement chain is
``canon_plasma -> accelerateur_de_particules -> supercalculateur -> garage``.
``supercalculateur`` is an *upgrade* that takes ~215 s.

Without the backfill the AI only starts ``accelerateur_de_particules``
when the plan reaches that token.  With the backfill it asks for the
missing buildings as soon as the current line needs them.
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

WATCH = (
    "accelerateur_de_particules",
    "supercalculateur",
    "garage",
    "canon_plasma",
)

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

first_seen = {}
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    for u in robot.units:
        tn = getattr(u, "type_name", "")
        if tn in WATCH and tn not in first_seen:
            first_seen[tn] = world.time
    if all(k in first_seen for k in ("accelerateur_de_particules",)):
        break

print(f"mode={MODE} seed={SEED}")
for k in WATCH:
    t = first_seen.get(k)
    print(f"  {k:32s} first_seen={t // 1000 if t else '-'}s")
