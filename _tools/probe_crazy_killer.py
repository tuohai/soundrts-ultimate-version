"""crazyMod: who kills the robot's army, and where? (seed 42)"""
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
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 30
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

# Where does each player stand?
print("=== starting squares / armies ===")
for p in world.players:
    b = [u for u in getattr(p, "units", ()) or () if getattr(u, "is_a_building", False)]
    arm = [u for u in getattr(p, "units", ()) or ()
           if isinstance(u, Soldier) and not u.is_a_building]
    print(f"  faction={getattr(p,'faction',None)} neutral={getattr(p,'neutral',None)} "
          f"buildings_at={Counter((u.type_name, getattr(u.place,'name',None)) for u in b)}")
    print(f"      army={Counter(u.type_name for u in arm)} "
          f"at={Counter(getattr(u.place,'name',None) for u in arm)}")

prev = {u.id: u for u in robot.units
        if isinstance(u, Soldier) and not u.is_a_building}
killed_by = Counter()
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    cur = {u.id: u for u in robot.units
           if isinstance(u, Soldier) and not u.is_a_building}
    for uid in prev:
        if uid in cur:
            continue
        u = prev[uid]
        place = getattr(u, "place", None)
        # who is standing on the same square?
        enemies = Counter()
        for p in world.players:
            if p is robot:
                continue
            for e in getattr(p, "units", ()) or ():
                if getattr(e, "place", None) is place:
                    enemies[(getattr(p, "faction", "?"), getattr(e, "type_name", "?"))] += 1
        killed_by[(u.type_name, getattr(place, "name", None), str(dict(enemies)))] += 1
    prev = cur

print("=== robot deaths (type, square, present enemies) ===")
for k, v in killed_by.most_common(15):
    print(f"  {k[0]:<20} sq={k[1]} x{v}: {k[2]}")
print("total deaths:", sum(killed_by.values()))
