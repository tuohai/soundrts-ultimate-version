# -*- coding: utf-8 -*-
"""jl3: measure the *actual* food gather rate per worker against the nominal one.

Instruments GatherOrder._continuous_gather_tick to accumulate, per AI:
  * seconds spent in the gather mode
  * internal food extracted while in the gather mode
and compares the effective rate with ``gather_rate farm`` (0.32/s).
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

# per-worker: seconds in gather mode, internal food extracted
gather_sec = defaultdict(float)
gather_food = defaultdict(int)
mode_sec = defaultdict(Counter)

_orig_tick = gathering_mod.GatherOrder._continuous_gather_tick


def patched_tick(self):
    pl = getattr(self.unit, "player", None)
    before = self._cargo_amount()
    last = getattr(self, "_cont_last_t", None)
    now = self.unit.place.world.time
    _orig_tick(self)
    after = self._cargo_amount()
    if pl in comps and last is not None:
        dt = (now - last) / 1000.0
        if dt > 0:
            gather_sec[pl] += dt
            gather_food[pl] += max(0, after - before)


gathering_mod.GatherOrder._continuous_gather_tick = patched_tick

# track the mode of every worker each tick
_orig_execute = gathering_mod.GatherOrder.execute
_last_mode = {}


def patched_execute(self):
    pl = getattr(self.unit, "player", None)
    if pl in comps:
        now = self.unit.place.world.time
        prev = _last_mode.get((pl, self.unit.id))
        if prev is not None:
            mode_sec[pl][f"{prev[0]}:{prev[1]}"] += (now - prev[2]) / 1000.0
        _last_mode[(pl, self.unit.id)] = (self.unit.id, self.mode, now)
    return _orig_execute(self)


gathering_mod.GatherOrder.execute = patched_execute

while world.time < 12 * 60 * 1000:
    world.update()

print("=== gather-mode efficiency (whole run) ===")
for c in comps:
    sec = gather_sec[c]
    food = gather_food[c]
    rate = (food / PRECISION) / sec if sec else 0.0
    print(f"{c.faction:9s} gather_sec={sec:7.0f} food={food/PRECISION:8.1f} "
          f"eff_rate={rate:5.3f}/s (nominal 0.32) "
          f"vils={len(getattr(c, '_workers', ()) or ())}")
    top = mode_sec[c].most_common(8)
    print("      modes:", " ".join(f"{k}={v:.0f}s" for k, v in top))
