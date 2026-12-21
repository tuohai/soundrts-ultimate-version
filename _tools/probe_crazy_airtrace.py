"""crazyMod: trace the vaisseau_laser after it hits the invisible hatchery.

It dealt 7000 damage once, then stopped. Why?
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
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 8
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


issued = False
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    notes = robot._hidden_building_notes_alive()
    c = couveuse()
    ship = None
    for u in robot.units:
        if u.type_name == "vaisseau_laser":
            ship = u
            break
    if not issued and notes:
        for u in robot.units:
            if u.type_name == "vaisseau_laser":
                u.take_order(["attack", notes[0].id], imperative=True)
                print(f"t={world.time/1000:.0f}s ORDERED ship id={u.id}")
                issued = True
    if issued and ship is not None and world.time % 2000 < 100:
        o = ship.orders[0] if ship.orders else None
        tgt = getattr(o, "target", None)
        c2 = couveuse()
        d = None
        if c2 is not None:
            from soundrts.lib.nofloat import int_distance
            d = int_distance(ship.x, ship.y, c2.x, c2.y)
        print(f"  t={world.time/1000:.0f}s ship hp={ship.hp} sq={getattr(ship.place,'id',None)} "
              f"orders={[getattr(x,'keyword',None) for x in ship.orders]} "
              f"target_is_couveuse={tgt is c2} "
              f"dist={d} couveuse_hp={getattr(c2,'hp',None)} "
              f"in_range={ship.in_ranged_range(c2) if c2 else None} "
              f"can_attack={ship.can_attack(c2) if c2 else None} "
              f"perceived={c2 in robot.perception if c2 else None} "
              f"mem={c2 in robot.memory if c2 else None}")
