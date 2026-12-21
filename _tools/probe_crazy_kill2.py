"""crazyMod: who is hostile to the robot AI, and who kills its attackers?

Prints each player's alliance/neutral flags from the robot's point of view,
and (optionally) logs damage sources.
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
zerg = next(c for c in comps if c.faction == "vermine")

print("--- from robot's point of view ---")
for p in world.players:
    print(f"  id={p.id} faction={getattr(p,'faction',None)} "
          f"client.alliance={getattr(getattr(p,'client',None),'alliance',None)} "
          f"neutral={getattr(p,'neutral',None)} "
          f"is_enemy={robot.player_is_an_enemy(p)} "
          f"hostile={robot.player_is_a_hostile_enemy(p)} "
          f"units={len(getattr(p,'units',()) or ())}")

# Track robot combat unit deaths and the enemies near them.
print("\n--- deaths: enemies within 3000mm of the corpse ---")
prev_alive = {u.id: u for u in robot.units}
notes = None
for step in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    cur = {u.id: u for u in robot.units}
    dead = [uid for uid in prev_alive if uid not in cur]
    for uid in dead:
        u = prev_alive[uid]
        if getattr(u, "is_a_building", False):
            continue
        place = getattr(u, "place", None)
        near = []
        for p in world.players:
            for e in getattr(p, "units", ()) or ():
                ep = getattr(e, "place", None)
                if place is None or ep is None:
                    continue
                if ep is place:
                    near.append((getattr(p, "faction", "?"),
                                 getattr(e, "type_name", "?")))
        print(f"  t={world.time/1000:.0f}s {u.type_name} died in sq "
              f"{getattr(place,'id',None)} enemies_here={Counter(near)}")
    prev_alive = cur
