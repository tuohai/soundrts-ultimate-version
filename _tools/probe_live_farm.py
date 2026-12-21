# -*- coding: utf-8 -*-
"""Inspect a live farm instance's production_cost / type attrs."""
import os
import sys
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from soundrts import config

config.mods = "aoe2"
from soundrts.lib.resource import res

res.set_mods("aoe2")
res.load_rules_and_ai()

from soundrts.definitions import rules
from soundrts.lib.nofloat import PRECISION
from soundrts.world import World
from soundrts.worldclient import DirectClient, DummyClient

MAP = ROOT / "mods" / "aoe2" / "multi" / "jl3.txt"


class _StubInterface:
    def queue_srv_event(self, *a, **k):
        pass

    def __getattr__(self, n):
        return lambda *a, **k: None


world = World([], 42)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * PRECISION)
world._build_map()
human = DirectClient("idle_human", None)
human.faction = "britons"
human.alliance = "1"
human.interface = _StubInterface()
clients = [human]
for i, fac in enumerate(["franks", "chinese", "mongols"]):
    c = DummyClient("intermediate")
    c.faction = fac
    c.alliance = str(i + 2)
    clients.append(c)
world.populate_map(clients, random_starts=False, equivalents=True)

for _ in range(4000):
    world.update()
    found = False
    for p in world.players:
        for u in p.units:
            if getattr(u, "type_name", "") in ("farm", "pasture"):
                print("=== live farm ===")
                print("  type_name:", u.type_name)
                print("  instance production_cost:", getattr(u, "production_cost", "MISSING"))
                print("  instance cost:", getattr(u, "cost", "MISSING"))
                print("  instance auto_cultivate:", getattr(u, "auto_cultivate", "MISSING"))
                print("  instance resource_qty:", getattr(u, "resource_qty", "MISSING"))
                print("  instance is_producing:", getattr(u, "is_producing", "MISSING"))
                print("  type.production_cost:", getattr(u.type, "production_cost", "MISSING"))
                print("  type.cost:", getattr(u.type, "cost", "MISSING"))
                print("  type.auto_cultivate:", getattr(u.type, "auto_cultivate", "MISSING"))
                print("  mro:", [c.__name__ for c in type(u).__mro__][:8])
                found = True
                break
        if found:
            break
    if found:
        break
