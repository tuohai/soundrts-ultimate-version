"""crazyMod: who kills the AI's attackers on the way to the hidden hatchery?

For every robot combat unit that dies, report the enemies standing in its
square and their owners, so we can see whether the neutral army in sq 7
(the ``computer_only`` force) is the wall the attackers die on.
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
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 12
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

print("--- players / alliances ---")
for p in world.players:
    print(f"  id={getattr(p,'id',None)} faction={getattr(p,'faction',None)} "
          f"alliance={getattr(p,'alliance',None)} units={len(getattr(p,'units',()) or ())} "
          f"ai={getattr(p,'AI_type',None)}")

known = {u.id for u in robot.units}
death_log = []
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    alive = {u.id for u in robot.units}
    for uid in known - alive:
        pass
    known = alive

# Now: for each enemy player, what units are near sq 6/7?
print("\n--- who is hostile to robotique? ---")
for p in world.players:
    if p is robot:
        continue
    units = list(getattr(p, "units", ()) or ())
    by_sq = Counter(getattr(u.place, "id", None) for u in units)
    print(f"  faction={getattr(p,'faction',None)} alliance={getattr(p,'alliance',None)} "
          f"n={len(units)} squares={dict(by_sq)}")
    # test hostility
    try:
        hostile = robot.is_enemy(p)
    except Exception as e:
        hostile = f"err {e}"
    print(f"      robot.is_enemy({getattr(p,'faction',None)}) = {hostile}")
