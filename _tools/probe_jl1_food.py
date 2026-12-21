"""AoE2 jl1: measure food income per source and worker time usage."""
from __future__ import annotations

import collections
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
COMPS = set(comps)

_orig = Building.extract_resource


def extract(self, qty):
    r = _orig(self, qty)
    if r and getattr(self, "player", None) in COMPS:
        key = (self.player.faction, getattr(self, "type_name", "?"), getattr(self, "id", "?"))
        FOOD_EXTRACT[key] = FOOD_EXTRACT.get(key, 0) + r
    return r


Building.extract_resource = extract

FOOD_EXTRACT = {}
last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] >= 60000:
        last[0] = t
        print(f"=== t={t//1000}s")
        for k, v in sorted(FOOD_EXTRACT.items(), key=lambda kv: -kv[1])[:10]:
            print(f"    {v/1000:8.1f} {k}")
        FOOD_EXTRACT.clear()
        for c in comps:
            modes = collections.Counter()
            for u in c._workers:
                go = c._worker_gather_order(u)
                if go is None:
                    modes["nogather"] += 1
                else:
                    m = getattr(go, "mode", None) or "None"
                    modes[f"r{c._target_resource_index(getattr(go,'target',None))}:{m}"] += 1
            farms = [u for u in c.units if getattr(u, "auto_cultivate", 0)]
            print(f"    {c.faction} food={c.resources[2]/1000:.0f} wood={c.resources[1]/1000:.0f} "
                  f"nw={len(c._workers)} modes={dict(modes)} "
                  f"farms={[(f.id, f.resource_qty) for f in farms]}")
