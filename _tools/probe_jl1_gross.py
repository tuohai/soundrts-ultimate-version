"""AoE2 jl1: gross food income and time-to-feudal for N extra start-square meadows."""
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
    from soundrts.worldunit.worldcreature import Building

sys.argv = saved

logging.disable(logging.WARNING)
config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()

MAP = ROOT / "mods" / "aoe2" / "multi" / (sys.argv[2] if len(sys.argv) > 2 else "jl1.txt")
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 14
EXTRA = int(sys.argv[3]) if len(sys.argv) > 3 else 0

text = MAP.read_text(encoding="utf-8")
if EXTRA:
    starts = []
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("starting_squares"):
            starts = s.split()[1:]
    for _ in range(EXTRA):
        text += f"\nadditional_meadows {' '.join(starts)}"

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
COMPS = set(comps)

_orig = Building.extract_resource
gross = {}


def extract(self, qty):
    r = _orig(self, qty)
    if r and getattr(self, "player", None) in COMPS:
        p = self.player
        gross[p.faction] = gross.get(p.faction, 0) + r
    return r


Building.extract_resource = extract

feudal_at = {}
last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    for c in comps:
        if c.faction in feudal_at:
            continue
        if "feudal_age" in (getattr(c, "upgrades", None) or []):
            feudal_at[c.faction] = world.time
            continue
        for u in c.units:
            for o in getattr(u, "orders", None) or ():
                if getattr(o, "keyword", None) == "advance":
                    t = getattr(o, "type", None)
                    tn = getattr(t, "__name__", None) or getattr(t, "type_name", None)
                    if tn == "feudal_age":
                        feudal_at[c.faction] = world.time
    if world.time - last[0] >= 120000:
        last[0] = world.time
        for c in comps:
            farms = [
                str(u.place)
                for u in c.units
                if getattr(u, "type_name", None) == "farm"
            ]
            print(
                f"t={world.time//1000}s {c.faction} food={c.resources[2]//1000} "
                f"wood={c.resources[1]//1000} nw={len(c._workers)} "
                f"gross_food={gross.get(c.faction, 0)//1000} farms={farms}"
            )

print("=== summary ===")
for c in comps:
    print(
        f"{c.faction}: food={c.resources[2]//1000} gross={gross.get(c.faction,0)//1000} "
        f"feudal_at={feudal_at.get(c.faction)} "
        f"farm_places={[str(u.place) for u in c.units if getattr(u,'type_name',None)=='farm']}"
    )
