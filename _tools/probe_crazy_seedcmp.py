"""crazyMod: why does seed 42 still not kill the invisible hatchery?

seed 99 / 1234 now kill it; seed 42 does not.  Compare the two.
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
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 20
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
zerg = next(c for c in comps if c.faction == "vermine")


def couveuse():
    for u in zerg.units:
        if u.type_name == "couveuse":
            return u
    return None


next_report = 0
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    if world.time < next_report:
        continue
    next_report += 30000
    c = couveuse()
    notes = robot._hidden_building_notes_alive()
    strike = robot._hidden_enemy_strike_units()
    ships = [u for u in robot.units if u.type_name == "vaisseau_laser"]
    print(f"t={world.time/1000:.0f}s couveuse_hp={getattr(c,'hp',None)} "
          f"notes={len(notes)} strike={Counter(u.type_name for u in strike)} "
          f"ships={len(ships)}")
    for s in ships:
        o = s.orders[0] if s.orders else None
        print(f"      ship hp={s.hp} sq={getattr(s.place,'id',None)} "
              f"orders={[getattr(x,'keyword',None) for x in s.orders]} "
              f"tgt={getattr(o,'target',None) and getattr(o.target,'type_name',None)}")
print("FINAL couveuse hp:", getattr(couveuse(), "hp", None))
