"""AoE2 jl3: instrument the AI's worker-to-resource assignment each turn."""
from __future__ import annotations

import logging
import os
import sys
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
logging.disable(logging.CRITICAL)
sys.argv = [sys.argv[0]]

from soundrts import config
from soundrts.definitions import VIRTUAL_TIME_INTERVAL, rules
from soundrts.lib.nofloat import PRECISION
from soundrts.lib.resource import res

config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()

from soundrts.world import World
from soundrts.worldclient import DummyClient
from soundrts.worldplayercomputer import Computer

MAP = sys.argv[1] if len(sys.argv) > 1 else "jl3.txt"
MINUTES = float(sys.argv[2]) if len(sys.argv) > 2 else 26
SEED = int(sys.argv[3]) if len(sys.argv) > 3 else 42
EVERY = float(sys.argv[4]) if len(sys.argv) > 4 else 60.0

root = Path(__file__).resolve().parents[1]
p = root / "mods" / "aoe2" / "multi" / MAP

world = World([], SEED)
world._parse_map(p.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * PRECISION)
world._build_map()
p1 = DummyClient("intermediate")
p1.faction = "britons"
p1.alliance = "1"
p2 = DummyClient("intermediate")
p2.faction = "franks"
p2.alliance = "2"
world.populate_map([p1, p2], random_starts=False, equivalents=True)

comps = [
    x for x in world.players if isinstance(x, Computer) and getattr(x, "AI_type", None) == "intermediate"
]

_orig = Computer._send_workers_toward_resources
LOG = []


def patched(self, resource_indices, max_workers=None):
    before = {}
    for u in getattr(self, "_workers", ()) or ():
        if u.orders and u.orders[0].keyword == "gather":
            i = self._target_resource_index(u.orders[0].target)
            before[i] = before.get(i, 0) + 1
    r = _orig(self, resource_indices, max_workers)
    after = {}
    for u in getattr(self, "_workers", ()) or ():
        if u.orders and u.orders[0].keyword == "gather":
            i = self._target_resource_index(u.orders[0].target)
            after[i] = after.get(i, 0) + 1
    n_w = len(getattr(self, "_workers", ()) or ())
    try:
        wcap = self._wood_gather_worker_cap(n_w)
    except Exception:
        wcap = "?"
    try:
        food_wins = self._dark_age_food_outranks_wood()
    except Exception:
        food_wins = "?"
    try:
        saving = self._saving_food_for_age()
    except Exception:
        saving = "?"
    LOG.append(
        f"      req={list(resource_indices)} before={before} after={after} "
        f"n_w={n_w} wcap={wcap} food_wins={food_wins} saving={saving}"
    )
    return r


Computer._send_workers_toward_resources = patched

limit_ms = int(MINUTES * 60 * 1000)
ticks = int(limit_ms / VIRTUAL_TIME_INTERVAL)
next_report = 0
for i in range(ticks):
    world.update()
    if world.time >= next_report:
        next_report += int(EVERY * 1000)
        for c in comps:
            rl = list(getattr(c, "resources", []) or [])
            disp = [round(x / PRECISION, 1) for x in rl]
            print(f"t={world.time/1000:6.0f}s {getattr(c,'faction','?'):9s} res={disp} nw={len(getattr(c,'_workers',()) or ())}")
            for ln in LOG:
                print(ln)
            LOG.clear()
    if any("feudal_age" in (getattr(c, "upgrades", None) or []) for c in comps):
        print("FEUDAL at", world.time / 1000, "s")
        break
