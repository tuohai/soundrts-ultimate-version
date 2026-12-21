# -*- coding: utf-8 -*-
"""jl3: where does the food go? Farm extraction vs. player income.

Instruments:
  * Building.extract_resource on farms  -> internal food pulled out of a farm
  * Computer.store / player resources   -> food credited to the player
and prints, per AI and per minute:
  * extracted food per minute (internal -> display)
  * credited food per minute (internal -> display)
  * worker-seconds spent in each gather mode
"""
from __future__ import annotations

import logging
import os
import sys
import warnings
from collections import Counter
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
    from soundrts.worldunit import Building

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

# --- instrument farm extraction -------------------------------------
extracted = Counter()
_orig_extract = Building.extract_resource


def patched_extract(self, qty, *a, **k):
    out = _orig_extract(self, qty, *a, **k)
    pl = getattr(self, "player", None)
    if pl in comps and out:
        extracted[pl] += out
    return out


Building.extract_resource = patched_extract

# --- instrument player food credit ----------------------------------
credited = Counter()
_orig_store = type(comps[0]).store if comps else None

MINUTE = 60 * 1000
next_mark = 3 * MINUTE
prev_extract = Counter()
prev_food = {}

while world.time < 12 * MINUTE:
    world.update()
    if world.time < next_mark:
        continue
    m = next_mark // MINUTE
    next_mark += MINUTE
    for c in comps:
        r = list(getattr(c, "resources", []) or [])
        food = r[2] if len(r) > 2 else 0
        prev = prev_food.get(c, 0)
        prev_food[c] = food
        ex = extracted[c] - prev_extract[c]
        prev_extract[c] = extracted[c]
        print(
            f"{m:2d}m {c.faction:8s} credited={(food - prev) / PRECISION:+7.1f} "
            f"extracted={ex / PRECISION:7.1f} "
            f"vils={len(getattr(c, '_workers', ()) or ())} "
            f"foodhands={sum(1 for u in getattr(c, '_workers', ()) or () if u.orders and u.orders[0].keyword == 'gather' and c._target_resource_index(u.orders[0].target) == 2)}"
        )
    sys.stdout.flush()
