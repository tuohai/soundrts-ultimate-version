"""AoE2 jl1: why does nearest_warehouse pick the TC and not the nearby mill?"""
from __future__ import annotations

import logging
import os
import sys
import warnings
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

saved = sys.argv
sys.argv = [saved[0] if saved else "probe"]
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    from soundrts import config
    from soundrts.definitions import VIRTUAL_TIME_INTERVAL
    from soundrts.lib.resource import res
    from soundrts.world import World
    from soundrts.worldclient import DummyClient
    from soundrts.worldplayercomputer import Computer

sys.argv = saved

logging.disable(logging.WARNING)
config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()

MAP = ROOT / "mods" / "aoe2" / "multi" / (sys.argv[2] if len(sys.argv) > 2 else "jl1.txt")
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 12

world = World([], 42)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * 1000)
world._build_map()

clients = []
for faction, alliance in [("britons", "1"), ("franks", "2")]:
    c = DummyClient("intermediate")
    c.faction = faction
    c.alliance = alliance
    clients.append(c)
world.populate_map(clients, random_starts=False, equivalents=True)

comps = [
    p for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]
print("square_width =", world.square_width)

last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] >= 30000:
        last[0] = t
        for c in comps:
            farms = [u for u in c.units if getattr(u, "auto_cultivate", 0)]
            if not farms:
                continue
            f = farms[0]
            print(f"t={t//1000}s {c.faction} farm#{f.id} place=({f.place.x},{f.place.y})")
            cands = []
            for u in c.allied:
                for un in u.units:
                    if "resource3" in (getattr(un, "storable_resource_types", ()) or ()):
                        cands.append(un)
            for un in cands:
                p = un.place
                d_avoid = p.shortest_path_distance_to(f.place, c, avoid=True)
                d_plain = p.shortest_path_distance_to(f.place, c, avoid=False)
                print(f"    {un.type_name}#{un.id} pos=({p.x},{p.y}) "
                      f"lin={int(((p.x-f.place.x)**2+(p.y-f.place.y)**2)**0.5)} "
                      f"adj={c._warehouse_places_adjacent(p, f.place)} "
                      f"two={c._warehouse_places_two_hops(p, f.place)} "
                      f"d_avoid={d_avoid} d_plain={d_plain}")
            wh = c.nearest_warehouse(f.place, "resource3")
            print(f"    -> nearest_warehouse = {getattr(wh,'type_name',None)}#{getattr(wh,'id','?')}")
