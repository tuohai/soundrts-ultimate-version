"""crazyMod: can an AIR gunship (vaisseau_laser) kill the invisible hatchery?

Facts established:
  * ground path 8 -> 2 : 8-9-6-7-4-3-2   (sq 7 = 120 hostile units, wall)
  * air    path 8 -> 2 : 8-5-2           (flies straight over the wall)
  * ``vaisseau_laser`` = air + rdg 1.75 + rdg_range 7, but transport_capacity 1
    so ``_idle_fighters`` EXCLUDES it  ->  it never gets an attack order.
  * ``drone`` = air + invisible + is_a_detector (transport_volume, no capacity)
    so it IS in ``_idle_fighters`` but has no weapon.

This probe force-issues the handle-bound attack order to the air gunship and
watches the invisible hatchery's hp.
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
    if not issued and notes:
        # Force the air gunship to take the handle-bound attack order.
        for u in robot.units:
            if u.type_name == "vaisseau_laser":
                u.take_order(["attack", notes[0].id], imperative=True)
                o = u.orders[0] if u.orders else None
                print(f"t={world.time/1000:.0f}s ordered vaisseau_laser "
                      f"id={u.id} -> {notes[0].type_name}#{notes[0].id} "
                      f"orders={[getattr(x,'keyword',None) for x in u.orders]} "
                      f"impossible={getattr(o,'is_impossible',None)}")
                issued = True
    if c is not None and world.time % 5000 < 100:
        print(f"  t={world.time/1000:.0f}s couveuse hp={c.hp} "
              f"place={getattr(c.place,'id',None)} "
              f"perceived={c in robot.perception}")
print(f"FINAL couveuse hp={getattr(couveuse(), 'hp', None)}")
