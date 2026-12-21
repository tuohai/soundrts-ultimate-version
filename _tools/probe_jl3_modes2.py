# -*- coding: utf-8 -*-
"""jl3: aggregate the gather-mode breakdown per AI + count order resets.

Per AI and per 60s window:
  * worker-seconds in each gather mode (gather / go_gather / bring_back / store)
  * how many times a gather order was (re)created
  * how many times the continuous accumulator was reset mid-trip
"""
from __future__ import annotations

import logging
import os
import sys
import warnings
from collections import Counter, defaultdict
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

logging.getLogger().setLevel(logging.CRITICAL)
for _n in ("warning", "info", "debug", "error"):
    setattr(logging, _n, lambda *a, **k: None)

saved = sys.argv
sys.argv = [sys.argv[0]]
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    from soundrts import config

    config.debug_mode = 0
    config.mods = "aoe2"
    from soundrts.lib.resource import res

    res.set_mods("aoe2")
    res.load_rules_and_ai()
    from soundrts.lib.nofloat import PRECISION
    from soundrts.world import World
    from soundrts.worldclient import DirectClient, DummyClient
    from soundrts.worldplayercomputer import Computer
    from soundrts.worldorders import gathering as gathering_mod
    from soundrts.worldunit import Creature

sys.argv = saved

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

comps = [
    p
    for p in world.players
    if isinstance(p, Computer) and getattr(p.client, "AI_type", None) == "intermediate"
]

mode_sec = defaultdict(Counter)
_last = {}
new_orders = Counter()
resets = Counter()

_orig_exec = gathering_mod.GatherOrder.execute


def patched_exec(self):
    pl = getattr(self.unit, "player", None)
    if pl in comps:
        now = self.unit.place.world.time
        key = (pl, self.unit.id)
        prev = _last.get(key)
        if prev is not None:
            mode_sec[pl][prev[0]] += (now - prev[1]) / 1000.0
        _last[key] = (self.mode, now)
    return _orig_exec(self)


gathering_mod.GatherOrder.execute = patched_exec

# count gather-order creations and accumulator resets
_orig_take = Creature.take_order


def patched_take(self, order, *a, **k):
    pl = getattr(self, "player", None)
    if pl in comps and order and str(order[0]) == "gather":
        new_orders[pl] += 1
    return _orig_take(self, order, *a, **k)


Creature.take_order = patched_take

_orig_tick = gathering_mod.GatherOrder._continuous_gather_tick


def patched_tick(self):
    pl = getattr(self.unit, "player", None)
    if pl in comps:
        before = getattr(self, "_cont_accum", 0.0) or 0.0
        _orig_tick(self)
        after = getattr(self, "_cont_accum", 0.0) or 0.0
        if before > 0 and after < before:
            resets[pl] += 1
    return None


gathering_mod.GatherOrder._continuous_gather_tick = patched_tick

MINUTE = 60 * 1000
next_mark = 4 * MINUTE
prev_modes = {c: Counter() for c in comps}
prev_orders = Counter()
prev_resets = Counter()

while world.time < 14 * MINUTE:
    world.update()
    if world.time < next_mark:
        continue
    m = next_mark // MINUTE
    next_mark += MINUTE
    for c in comps:
        cur = mode_sec[c]
        delta = cur - prev_modes[c]
        prev_modes[c] = cur.copy()
        total = sum(delta.values())
        parts = " ".join(f"{k}={v:.0f}" for k, v in delta.most_common(6))
        print(
            f"{m:2d}m {c.faction:8s} worker_s={total:5.0f} {parts} "
            f"| new_gather={new_orders[c] - prev_orders[c]:3d} "
            f"accum_resets={resets[c] - prev_resets[c]:3d}"
        )
        prev_orders[c] = new_orders[c]
        prev_resets[c] = resets[c]
    sys.stdout.flush()
