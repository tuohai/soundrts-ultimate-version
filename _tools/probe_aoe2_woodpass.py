# -*- coding: utf-8 -*-
"""AoE2 jl3: why is wood never gathered?  Trace the wood pass internals."""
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
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 4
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
state = {"n": 0}


def patched(self, resource_indices, max_workers=None):
    if self is c and 1 in (resource_indices or []):
        state["n"] += 1
        if state["n"] <= 12:
            nw = len(getattr(self, "_workers", ()) or ())
            print(f"t={self.world.time//1000}s WOOD PASS nworkers={nw}")
            for u in getattr(self, "_workers", ()) or ():
                orders = getattr(u, "orders", ()) or ()
                kw = getattr(orders[0], "keyword", None) if orders else None
                tgt = getattr(orders[0], "target", None) if orders else None
                print(
                    "   worker",
                    getattr(u, "type_name", "?"),
                    "kw=", kw,
                    "tgt=", getattr(tgt, "type_name", None),
                    "rtype=", getattr(tgt, "resource_type", None),
                    "inside=", getattr(u, "is_inside", False),
                )
    return orig(self, resource_indices, max_workers)


Computer._send_workers_toward_resources = patched

# Also trace who calls with wood
orig_gather = Computer.gather


def patched_gather(self, cost, population):
    if self is c:
        missing = self.missing_resources(cost)
        if 1 in missing:
            print(
                f"t={self.world.time//1000}s gather missing={missing} cost={cost} "
                f"wood={getattr(self,'resources',[0,0])[1]//1000}"
            )
        elif 2 in missing:
            need_w = self._cultivate_missing_wood()
            print(
                f"t={self.world.time//1000}s gather missing={missing} "
                f"cultivate_need_wood={need_w} wood={getattr(self,'resources',[0,0])[1]//1000}"
            )
    return orig_gather(self, cost, population)


Computer.gather = patched_gather

for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
