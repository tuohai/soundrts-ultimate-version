# -*- coding: utf-8 -*-
"""AoE2 jl3: trace every _send_workers_toward_resources pass."""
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
    from soundrts.worldclient import DummyClient
    from soundrts.worldplayercomputer import Computer
sys.argv = saved

logging.disable(logging.WARNING)
config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()

MAPNAME = sys.argv[1] if len(sys.argv) > 1 else "jl3.txt"
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 6
SEED = int(sys.argv[3]) if len(sys.argv) > 3 else 42
WHICH = int(sys.argv[4]) if len(sys.argv) > 4 else 0
MAP = ROOT / "mods" / "aoe2" / "multi" / MAPNAME

world = World([], SEED)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * 1000)
world._build_map()

p1 = DummyClient("intermediate")
p1.faction = "britons"
p1.alliance = "1"
p2 = DummyClient("intermediate")
p2.faction = "franks"
p2.alliance = "2"
world.populate_map([p1, p2], random_starts=False, equivalents=True)

comps = [
    x for x in world.players
    if isinstance(x, Computer) and getattr(x, "AI_type", None) == "intermediate"
]
c = comps[WHICH]
print("faction:", getattr(c, "faction", "?"))

orig = Computer._send_workers_toward_resources


def patched(self, resource_indices, max_workers=None):
    if self is c:
        r = list(getattr(self, "resources", []) or [])
        keep = self._keep_lumberjacks()
        nw = len(getattr(self, "_workers", ()) or ())
        print(
            f"  t={self.world.time//1000}s PASS idx={list(resource_indices)} "
            f"res={[round(x/1000) for x in r[:3]]} nworkers={nw} keepLumb={keep} "
            f"ageupFood={self._age_up_needs_food()} "
            f"woodcap={self._wood_gather_worker_cap(nw)}"
        )
    return orig(self, resource_indices, max_workers)


Computer._send_workers_toward_resources = patched

orig_gather = Computer.gather


def patched_gather(self, cost, population):
    if self is c:
        r = list(getattr(self, "resources", []) or [])
        print(
            f"  t={self.world.time//1000}s GATHER cost={cost} pop={population} "
            f"missing={self.missing_resources(cost)} "
            f"res={[round(x/1000) for x in r[:3]]} line={getattr(self,'_line_nb',None)}"
        )
    return orig_gather(self, cost, population)


Computer.gather = patched_gather

for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
