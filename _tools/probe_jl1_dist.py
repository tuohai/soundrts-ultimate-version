"""AoE2 jl1: distances between farm / mill / TC (the food trip cost)."""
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
    p
    for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]

for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()

for c in comps:
    print(f"--- {c.faction} ---")
    specials = {}
    for u in c.units:
        tn = getattr(u, "type_name", "?")
        if tn in ("farm", "mill", "frank_mill", "briton_mill", "town_center", "townhall"):
            specials.setdefault(tn, []).append(u)
    for tn, us in specials.items():
        for u in us:
            print(f"  {tn}#{getattr(u, 'id', '?')} place={getattr(u, 'place', None)}")
    names = list(specials)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            ua = specials[a][0]
            ub = specials[b][0]
            try:
                d = ua.place.shortest_path_distance_to(ub.place)
            except Exception as e:
                d = f"err {e}"
            print(f"    dist {a}->{b} = {d} ({int(d) / 800:.1f}s at 800 u/s)" if isinstance(d, int) else f"    dist {a}->{b} = {d}")
