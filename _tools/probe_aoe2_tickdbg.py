"""AoE2 jl3: inside the continuous gather tick — why is the harvest so slow?

Counts per AI:
  * tick entered, near_enough failures (worker pushed out of the farm),
  * accumulations that actually produced food,
  * total food extracted, and the time spent in each branch.
"""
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
    from soundrts.worldclient import DirectClient, DummyClient
    from soundrts.worldplayercomputer import Computer
    from soundrts.worldorders.gathering import GatherOrder
sys.argv = saved

logging.disable(logging.WARNING)
config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()

MAPNAME = sys.argv[1] if len(sys.argv) > 1 else "jl3.txt"
MINUTES = float(sys.argv[2]) if len(sys.argv) > 2 else 5
SEED = int(sys.argv[3]) if len(sys.argv) > 3 else 42
MAP = ROOT / "mods" / "aoe2" / "multi" / MAPNAME


class _StubInterface:
    def queue_srv_event(self, *args, **kwargs):
        pass

    def __getattr__(self, name):
        return lambda *a, **k: None


world = World([], SEED)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * 1000)
world._build_map()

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
comp_of = {id(c): c for c in comps}
STATS = collections.defaultdict(collections.Counter)

_orig_tick = GatherOrder._continuous_gather_tick
_orig_near = GatherOrder._gather_near_enough


def _ai_of(unit):
    p = getattr(unit, "player", None)
    return comp_of.get(id(p))


def _near(self):
    r = _orig_near(self)
    c = _ai_of(self.unit)
    if c is not None:
        tgt = getattr(self, "target", None)
        tn = getattr(tgt, "type_name", None) if tgt is not None else None
        if tn == "farm":
            STATS[id(c)]["near_farm_ok" if r else "near_farm_FAIL"] += 1
    return r


def _tick(self):
    c = _ai_of(self.unit)
    tgt = getattr(self, "target", None)
    tn = getattr(tgt, "type_name", None) if tgt is not None else None
    before = getattr(self.unit, "cargo", None)
    _orig_tick(self)
    if c is not None and tn == "farm":
        after = getattr(self.unit, "cargo", None)
        b = before[1] if before else 0
        a = after[1] if after else 0
        if a > b:
            STATS[id(c)]["food_extracted"] += a - b
        if getattr(self, "mode", None) == "go_gather":
            STATS[id(c)]["pushed_to_go_gather"] += 1


GatherOrder._gather_near_enough = _near
GatherOrder._continuous_gather_tick = _tick

for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()

for ci, c in enumerate(comps):
    units = list(getattr(c, "units", ()) or ())
    farms = [u for u in units if getattr(u, "type_name", "") == "farm"]
    print(f"--- AI{ci} {c.faction} food_bank={c.resources[2] // 1000} "
          f"farms={len(farms)} farmqty={[f.resource_qty for f in farms]} ---")
    for k, v in STATS[id(c)].most_common():
        if k == "food_extracted":
            print(f"   {k:<24} {v / 1000.0:.1f} food")
        else:
            print(f"   {k:<24} {v}")
