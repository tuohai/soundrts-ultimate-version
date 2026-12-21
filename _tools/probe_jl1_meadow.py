"""AoE2 jl1: does giving the mill's square a free build slot put the farm next to it?

Also measures the food income effect.
"""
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
EXTRA_MEADOWS = int(sys.argv[3]) if len(sys.argv) > 3 else 0

text = MAP.read_text(encoding="utf-8")
if EXTRA_MEADOWS:
    # One extra build slot on each starting square.
    starts = []
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("starting_squares"):
            starts = s.split()[1:]
    extra = " ".join(starts) if starts else ""
    lines = []
    for _ in range(EXTRA_MEADOWS):
        lines.append(f"additional_meadows {extra}")
    text = text + "\n" + "\n".join(lines) + "\n"

world = World([], 42)
world._parse_map(text)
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

last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    if world.time - last[0] >= 120000:
        last[0] = world.time
        for c in comps:
            farms = [
                (u.id, str(u.place))
                for u in c.units
                if getattr(u, "type_name", None) == "farm"
            ]
            print(
                f"t={world.time//1000}s {c.faction} food={c.resources[2]//1000} "
                f"wood={c.resources[1]//1000} farms={farms}"
            )

print("=== summary ===")
for c in comps:
    farms = [u for u in c.units if getattr(u, "type_name", None) == "farm"]
    mills = [
        u
        for u in c.units
        if getattr(u, "type_name", None) in ("mill", "frank_mill", "briton_mill")
    ]
    print(f"{c.faction}: food={c.resources[2]//1000} farms={[(f.id, str(f.place)) for f in farms]}")
    for f in farms:
        for m in mills:
            try:
                d = f.place.shortest_path_distance_to(m.place)
            except Exception:
                d = None
            print(f"    farm {f.id} -> mill {m.id}: {d}")
    has_feudal = "feudal_age" in (getattr(c, "upgrades", None) or [])
    adv = False
    for u in c.units:
        for o in getattr(u, "orders", None) or ():
            if getattr(o, "keyword", None) == "advance":
                adv = True
    print(f"    feudal researched={has_feudal} advancing={adv}")
