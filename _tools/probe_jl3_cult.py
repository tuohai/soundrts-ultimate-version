# -*- coding: utf-8 -*-
"""jl3: trace the farm recultivate order attempt every AI turn."""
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
TARGET = [c for c in comps if c.faction == "franks"][0]

# Trace why the farm is not restarted: patch _idle_resource_buildings_produce.
reasons = Counter()
_orig = Computer._idle_resource_buildings_produce


def patched(self):
    if self is not TARGET:
        return _orig(self)
    for u in getattr(self, "units", ()) or ():
        if not getattr(u, "auto_cultivate", 0):
            continue
        if getattr(u, "is_producing", False) or getattr(u, "orders", None):
            continue
        if getattr(u, "resource_qty", 0) > 0:
            continue
        prod = getattr(u, "production_cost", None)
        if prod is None:
            prod = getattr(getattr(u, "type", None), "production_cost", None)
        prod = prod or ()
        res = list(getattr(self, "resources", []) or [])
        wood = res[1] // 1000 if len(res) > 1 else 0
        reasons[
            (
                "afford" if not self._can_afford_production_cost(u) else "OK",
                "steal_wood"
                if self._would_spend_past_plan_building(prod, ignore_age_defer=True)
                else "-steal",
                "keep_farms" if self._should_keep_farms_producing() else "-keep",
                f"wood={wood}",
            )
        ] += 1
    return _orig(self)


Computer._idle_resource_buildings_produce = patched

while world.time < 10 * 60 * 1000:
    world.update()

print("=== recultivate attempts (franks) ===")
for k, v in reasons.most_common(25):
    print(f"  {v:6d}  {k}")

r = list(getattr(TARGET, "resources", []) or [])
print(f"\nfinal food={r[2]//1000} wood={r[1]//1000}")
farms = [
    u for u in getattr(TARGET, "units", []) or [] if getattr(u, "type_name", None) == "farm"
]
print(f"farms={len(farms)} qtys={[f.resource_qty//1000 for f in farms]}")
