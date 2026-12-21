"""AoE2 jl1: farm <-> dropoff path distance + per-farmer throughput."""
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

last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] >= 60000:
        last[0] = t
        for c in comps:
            out = []
            for u in c.units:
                tn = getattr(u, "type_name", None)
                if tn not in ("farm", "mill", "frank_mill", "town_center"):
                    continue
                wh = c.nearest_warehouse(u.place, "resource3")
                wp = getattr(wh, "place", None) if wh else None
                d = None
                if wp is not None and wp is not u.place:
                    d = u.place.shortest_path_distance_to(wp, c, avoid=True)
                out.append(
                    f"{tn}#{u.id}->{getattr(wh,'type_name',None)}"
                    f"#{getattr(wh,'id','?')} d={d}"
                )
            print(f"t={t//1000}s {c.faction} food={c.resources[2]/1000:.0f} " + " | ".join(out))
