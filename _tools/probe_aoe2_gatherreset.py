"""AoE2 jl3: instrument continuous gather to find why gather-mode time is short.

Counts: gather order re-issues per worker, `_cont_accum` resets, and the
time actually spent in the "gather" mode vs. the theoretical cycle time.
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
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 10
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

from soundrts.worldunit.worldcreature import Creature
from soundrts.worldorders.gathering import GatherOrder

stats = collections.defaultdict(collections.Counter)
mode_seq = collections.defaultdict(collections.Counter)

_orig_take = Creature.take_order
_orig_tick = GatherOrder._continuous_gather_tick


def take_order(self, order, *a, **k):
    if getattr(self, "player", None) is target:
        stats["take_order"][str(order[0])] += 1
    return _orig_take(self, order, *a, **k)


def tick(self):
    u = self.unit
    if getattr(u, "player", None) is target:
        before = float(getattr(self, "_cont_accum", 0.0) or 0.0)
        r = _orig_tick(self)
        after = float(getattr(self, "_cont_accum", 0.0) or 0.0)
        if after < before:
            stats["cont_reset"]["reset"] += 1
        stats["cont"]["calls"] += 1
        return r
    return _orig_tick(self)


Creature.take_order = take_order
GatherOrder._continuous_gather_tick = tick

last_mode = {}


def sample():
    for u in getattr(target, "_workers", ()) or ():
        orders = getattr(u, "orders", None) or ()
        o = orders[0] if orders else None
        kw = getattr(o, "keyword", None)
        mode = getattr(o, "mode", None) if kw == "gather" else "notgather"
        if last_mode.get(u.id) != mode:
            mode_seq[u.id][f"{kw}:{mode}"] += 1
            last_mode[u.id] = mode


for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    sample()

print("take_order calls:", dict(stats["take_order"]))
print("cont ticks:", dict(stats["cont"]))
print("mode transitions per worker:")
for wid, cnt in mode_seq.items():
    print(f"  worker {wid}: {dict(cnt)}")
