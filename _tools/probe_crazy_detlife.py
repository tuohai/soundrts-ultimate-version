"""crazyMod: why does the AI build 54 detectors?

The AI should keep 2.  If it keeps building, the ones it built must be
dying (the sweep sends them into the 120-unit army at sq 1,2, where the
catapults one-shot them: capteur_mobile has hp_max 8).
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
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 15
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 42

from soundrts.worldunit import Soldier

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

# Track detector lifecycle.
prev = {}
deaths = Counter()
created = 0
next_report = 0
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    cur = {}
    for u in robot.units:
        if u.type_name != "capteur_mobile":
            continue
        cur[u.id] = u
        if u.id not in prev:
            created += 1
    for uid, u in prev.items():
        if uid not in cur:
            deaths[getattr(u, "place", None) and getattr(u.place, "name", None)] += 1
    prev = cur
    if world.time >= next_report:
        next_report += 120000
        det = [u for u in robot.units if u.type_name == "capteur_mobile"]
        print(f"t={world.time/1000:>6.0f}s detectors_alive={len(det)} "
              f"created={created} deaths={dict(deaths)} "
              f"sweep_active={getattr(robot,'_hidden_enemy_sweep_active',None)} "
              f"at={dict(Counter(getattr(u.place,'name',None) for u in det))}")
