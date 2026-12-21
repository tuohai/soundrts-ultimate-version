"""crazyMod: does the robot AI keep a strike force against the hidden base?"""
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
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 25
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
    p
    for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]
robot = next(c for c in comps if c.faction == "robotique")
zerg = next(c for c in comps if c.faction == "vermine")

INVISIBLE = ("couveuse", "pouponniere", "termitiere", "laboratoire_larvaire",
             "fertiliseur_transgenetique")

print(f"{'t(s)':>6} | army | strike | atkOrder | notes | invHP")
next_report = 60000
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t < next_report:
        continue
    next_report += 60000
    from soundrts.worldunit import Soldier
    army = [u for u in robot.units
            if isinstance(u, Soldier) and not getattr(u, "is_a_building", False)
            and (getattr(u, "mdg", 0) or getattr(u, "rdg", 0))]
    strike = robot._hidden_enemy_strike_units()
    atk = [u for u in robot.units
           if u.orders and getattr(u.orders[0], "keyword", None) == "attack"
           and any(getattr(u.orders[0], "target", None) is n
                   for n in robot._hidden_building_notes_alive())]
    inv = [b for b in zerg.units
           if b.is_a_building and b.type_name in INVISIBLE]
    print(f"{t/1000:>6.0f} | {len(army):>4} | {len(strike):>6} | "
          f"{len(atk):>8} | {len(robot._hidden_building_notes_alive()):>5} | "
          f"{[(b.type_name, b.hp) for b in inv]}")
