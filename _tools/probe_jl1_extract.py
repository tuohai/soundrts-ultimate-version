"""AoE2 jl1: log every food extraction source (which target yields food)."""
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
IDS = {id(c) for c in comps}

# patch extract_resource on buildings/deposits
import soundrts.worldresource as wr

EXTRACT = {}
_orig_extract = None


def install():
    global _orig_extract
    from soundrts.worldunit.worldbuilding import Building

    for cls in (Building, wr.Deposit):
        _orig_extract = cls.extract_resource

        def mk(cls, orig):
            def f(self, qty):
                r = orig(self, qty)
                pl = getattr(self, "player", None)
                if pl in comps and r and r > 0:
                    key = (pl.faction, getattr(self, "type_name", "?"),
                           getattr(self, "id", "?"))
                    EXTRACT[key] = EXTRACT.get(key, 0) + r
                return r
            return f

        cls.extract_resource = mk(cls, _orig_extract)


install()

last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] >= 60000:
        last[0] = t
        print(f"=== t={t//1000}s")
        for k, v in sorted(EXTRACT.items(), key=lambda kv: -kv[1])[:12]:
            print(f"    {v/1000:8.1f} {k}")
        EXTRACT.clear()
        for c in comps:
            farms = [u for u in c.units if getattr(u, "auto_cultivate", 0)]
            print(f"    {c.faction} food={c.resources[2]/1000:.0f} wood={c.resources[1]/1000:.0f} "
                  f"farms={[(f.id, f.resource_qty/1000, getattr(f,'current_production_mode',None)) for f in farms]}")
