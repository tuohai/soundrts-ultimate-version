"""AoE2 jl3: farm resource_qty units vs. extraction amounts.

The farm holds 175 food.  The continuous gather extracts
``rate * PRECISION * dt`` per tick (0.32 * 1000 * 0.3 = 96 internal units)
and calls ``target.extract_resource(96)``.  If the farm's ``resource_qty``
is in *display* units (175) instead of internal units (175000), the farm is
drained (and dies) almost instantly and the harvest collapses.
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
    from soundrts.definitions import VIRTUAL_TIME_INTERVAL, rules
    from soundrts.lib.resource import res
    from soundrts.lib.nofloat import PRECISION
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
WHICH = int(sys.argv[4]) if len(sys.argv) > 4 else 0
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
target = comps[WHICH]
print(f"watching {getattr(target, 'faction', '?')} id={target.id}")
print(f"PRECISION={PRECISION}")

extracted = []
from soundrts.worldunit.worldcreature import Creature

_orig_extract = None
from soundrts.worldresource import Deposit

# patch extract_resource on the farm building class to record amounts
farm_cls = rules.unit_class("farm")
_orig_farm_extract = getattr(farm_cls, "extract_resource", None)
print("farm class extract_resource:", _orig_farm_extract)


def patched(self, qty):
    r = _orig_farm_extract(self, qty)
    extracted.append((world.time // 1000, qty, r, getattr(self, "resource_qty", None)))
    return r


if _orig_farm_extract is not None:
    farm_cls.extract_resource = patched

last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 60000:
        continue
    last[0] = t
    farms = [
        (getattr(u, "resource_qty", None),
         getattr(u, "current_production_mode", None),
         getattr(u, "is_producing", None))
        for u in target.units
        if getattr(u, "type_name", "") == "farm"
    ]
    r = target.resources
    print(f"t={t // 1000:>5}s food={r[2] / 1000:.0f} farms={farms}")

print("extractions (t, requested, got, qty_after):", extracted[:40])
print("total extractions:", len(extracted))
if extracted:
    print("sum extracted:", sum(e[2] for e in extracted))
