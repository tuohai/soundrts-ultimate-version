"""AoE2 jl3: is _idle_resource_buildings_produce even reached for the farms?"""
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
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 6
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
    p
    for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]
target_ai = comps[0]
print(f"map={MAPNAME} comps={len(comps)}")

_orig_idle = Computer._idle_resource_buildings_produce
calls = [0]


def idle(self):
    calls[0] += 1
    if self is target_ai:
        farms = [
            u
            for u in self.units
            if getattr(u, "type_name", "") == "farm"
        ]
        if farms:
            print(
                f"IDLE t={world.time//1000} calls={calls[0]} farms={len(farms)} "
                f"modes={[getattr(u,'current_production_mode',None) for u in farms]} "
                f"qtys={[getattr(u,'resource_qty',0)//1000 for u in farms]} "
                f"prod={[getattr(u,'is_producing',False) for u in farms]} "
                f"orders={[[o.keyword for o in (u.orders or ())] for u in farms]}"
            )
    return _orig_idle(self)


Computer._idle_resource_buildings_produce = idle

for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()

print("total idle calls:", calls[0])
