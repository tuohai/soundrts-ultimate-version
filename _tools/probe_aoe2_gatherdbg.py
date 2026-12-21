"""AoE2 jl3: instrument GatherOrder to find where the harvest accumulator dies.

Counts, per AI:
  * how many GatherOrder objects are created (re-issues)
  * how many times the continuous accumulator was reset (fresh order)
  * how many times the worker was pushed out of "gather" mode (near_enough fail)
  * total food actually extracted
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
comp_of = {}
for c in comps:
    comp_of[id(c)] = c

STATS = collections.defaultdict(collections.Counter)

_orig_init = GatherOrder.__init__
_orig_tick = GatherOrder._continuous_gather_tick
_orig_exec = GatherOrder.execute


def _ai_of(unit):
    p = getattr(unit, "player", None)
    return comp_of.get(id(p))


def _init(self, unit, args):
    _orig_init(self, unit, args)
    c = _ai_of(unit)
    if c is not None:
        STATS[id(c)]["orders_created"] += 1


def _tick(self):
    c = _ai_of(self.unit)
    if c is not None:
        if getattr(self, "_cont_last_t", None) is None:
            STATS[id(c)]["tick_fresh_accum"] += 1
        else:
            STATS[id(c)]["tick_continue"] += 1
    _orig_tick(self)


def _exec(self):
    c = _ai_of(self.unit)
    if c is not None:
        mode = getattr(self, "mode", None)
        tgt = getattr(self, "target", None)
        tn = getattr(tgt, "type_name", None) if tgt is not None else None
        if mode == "gather" and tn == "farm":
            STATS[id(c)]["farm_gather_tick"] += 1
    _orig_exec(self)


GatherOrder.__init__ = _init
GatherOrder._continuous_gather_tick = _tick
GatherOrder.execute = _exec

for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()

for ci, c in enumerate(comps):
    units = list(getattr(c, "units", ()) or ())
    farms = [u for u in units if getattr(u, "type_name", "") == "farm"]
    food = c.resources[2] // 1000
    print(f"--- AI{ci} {c.faction} food_bank={food} farms={len(farms)} ---")
    for k, v in STATS[id(c)].most_common():
        print(f"   {k:<24} {v}")
