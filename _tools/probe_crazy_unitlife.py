"""crazyMod: do the trained units even exist? (seed 42)

137 "train tireur_magnetique" orders were issued, but only 2 units ever
existed.  Watch a single unit from order to disappearance.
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
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 10
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 42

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

from soundrts.worldunit import Soldier

# Track every unit the robot owns by id and its fate.
history = {}          # id -> list of (t, hp, place_name, in_players)
seen = set()
events = []


def _watch():
    now = set()
    for u in robot.units:
        now.add(u.id)
        prev = history.get(u.id)
        cur = (getattr(u, "hp", 0), getattr(u.place, "name", None),
               getattr(u, "is_inside", False))
        if prev is None:
            history[u.id] = cur
            events.append((world.time, "born", u.id, u.type_name, cur))
        elif prev != cur:
            history[u.id] = cur
            events.append((world.time, "changed", u.id, u.type_name, cur))
    for uid in list(history):
        if uid not in now and history[uid] is not None:
            events.append((world.time, "gone", uid,
                           history[uid], None))
            history[uid] = None


next_report = 0
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    _watch()
    if world.time < next_report:
        continue
    next_report += 60000
    print(f"t={world.time/1000:>5.0f}s army={robot.nb('tireur_magnetique')} "
          f"future={robot.future_nb('tireur_magnetique')} gold={robot.resources[0]}")

print("=== events for the first 8 tireur_magnetique ===")
n = 0
for e in events:
    if e[1] == "gone":
        continue
    if e[3] != "tireur_magnetique":
        continue
    print(f"  t={e[0]/1000:.1f}s {e[1]} id={e[2]} {e[3]} {e[4]}")
    n += 1
    if n > 30:
        break

print("=== event kinds ===")
print(Counter(e[1] for e in events))
print("=== all 'gone' events for tireur_magnetique (first 15) ===")
n = 0
for e in events:
    if e[1] != "gone":
        continue
    print(f"  t={e[0]/1000:.1f}s gone id={e[2]} last={e[3]}")
    n += 1
    if n > 15:
        break
