"""AoE2 jl3: farm instance introspection."""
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
    from soundrts.definitions import VIRTUAL_TIME_INTERVAL, rules
    from soundrts.lib.resource import res
    from soundrts.world import World
    from soundrts.worldclient import DirectClient, DummyClient
    from soundrts.worldplayercomputer import Computer
sys.argv = saved

logging.disable(logging.WARNING)
config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()

MAPNAME = sys.argv[1] if len(sys.argv) > 1 else "jl3.txt"
SEED = int(sys.argv[3]) if len(sys.argv) > 3 else 42
MAP = ROOT / "mods" / "aoe2" / "multi" / MAPNAME

world = World([], SEED)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * 1000)
world._build_map()


class _StubInterface:
    def queue_srv_event(self, *args, **kwargs):
        pass

    def __getattr__(self, name):
        return lambda *a, **k: None


human = DirectClient("idle_human", None)
human.faction = "britons"
human.alliance = "1"
human.interface = _StubInterface()
clients = [human]
for faction, alliance in [("franks", "2"), ("britons", "3"), ("franks", "4")]:
    c = DummyClient("intermediate")
    c.faction = faction
    c.alliance = alliance
    clients.append(c)
world.populate_map(clients, random_starts=False, equivalents=True)

comps = [
    p for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]

print("farm class:", rules.unit_class("farm"))
print("farm production_cost:", getattr(rules.unit_class("farm"), "production_cost", None))
print("farm resource_volume_start:", getattr(rules.unit_class("farm"), "resource_volume_start", None))
print("farm resource_volume_max:", getattr(rules.unit_class("farm"), "resource_volume_max", None))
print("farm production_qty:", getattr(rules.unit_class("farm"), "production_qty", None))
print("farm auto_cultivate:", getattr(rules.unit_class("farm"), "auto_cultivate", None))
print("farm production_type:", getattr(rules.unit_class("farm"), "production_type", None))
print("farm requirements:", getattr(rules.unit_class("farm"), "requirements", None))

seen = False
for _ in range(int((4 * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    if seen:
        break
    for c in comps:
        for u in getattr(c, "units", ()) or ():
            if getattr(u, "type_name", "") != "farm":
                continue
            print()
            print("farm instance:", type(u).__mro__[:4])
            print("  qty:", getattr(u, "resource_qty", None))
            print("  vol_max:", getattr(u, "resource_volume_max", None))
            print("  mode:", getattr(u, "current_production_mode", None))
            print("  auto_cultivate:", getattr(u, "auto_cultivate", None))
            print("  production_cost:", getattr(u, "production_cost", None))
            print("  is_producing:", getattr(u, "is_producing", None))
            print("  player wood:", c.resources[1] // 1000)
            print("  can_afford:", c._can_afford_production_cost(u))
            print("  missing:", list(c.missing_resources(getattr(u, "production_cost", None) or ())))
            print("  take_order:", u.take_order)
            seen = True
            break
