"""AoE2 jl3: instrument Computer.gather to see missing / cultivate wood."""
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
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 8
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
target = comps[-1]

_orig_gather = Computer.gather
_log = []


def gather(self, cost, population):
    if self is target:
        missing = self.missing_resources(cost)
        farms = []
        for u in getattr(self, "units", ()) or ():
            if getattr(u, "type_name", "") != "farm":
                continue
            farms.append(
                (
                    getattr(u, "resource_qty", 0),
                    getattr(u, "current_production_mode", None),
                    getattr(u, "is_producing", False),
                    len(getattr(u, "orders", ()) or ()),
                )
            )
        _log.append(
            {
                "t": world.time // 1000,
                "cost": tuple(cost),
                "missing": tuple(missing),
                "cult": self._cultivate_missing_wood() // 1000,
                "wood": self.resources[1] // 1000,
                "farms": farms,
            }
        )
    return _orig_gather(self, cost, population)


Computer.gather = gather

for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()

print("=== gather calls (deduped) ===")
prev = None
for e in _log:
    key = (e["cost"], e["missing"], e["cult"], e["wood"], tuple(e["farms"]))
    if key == prev:
        continue
    prev = key
    print(f"t={e['t']:>5}s cost={e['cost']} missing={e['missing']} "
          f"cultMiss={e['cult']} wood={e['wood']} farms(q,mode,prod,ord)={e['farms']}")
