# -*- coding: utf-8 -*-
"""jl3: trace the lumbermill-at-the-forest path.

The authentic AoE2 answer is a lumbermill built *at* the wood pile: the
lumberjack then walks ~2 tiles instead of 12-48.  This probe reports every
early-return in ``_build_a_warehouse_for`` for the wood deposits.
"""
from __future__ import annotations

import logging
import os
import sys
import warnings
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
FR = [c for c in comps if c.faction == "franks"][0]

reasons = {}
last = -1
while world.time < 12 * 60 * 1000:
    world.update()
    if world.time - last < 60 * 1000:
        continue
    last = world.time
    wood = (FR.resources[1] // 1000) if len(FR.resources) > 1 else 0
    # Reproduce the decision points of _build_a_warehouse_for for the wood
    # deposits the lumberjacks are actually working.
    targets = []
    for u in FR._workers:
        for o in getattr(u, "orders", None) or ():
            if o.keyword == "gather" and getattr(o.target, "resource_type", None) == "resource2":
                targets.append(o.target)
    seen = set()
    for dep in targets:
        tid = getattr(dep, "id", None) or id(dep)
        if tid in seen:
            continue
        seen.add(tid)
        place = dep.place
        nearby = [
            v
            for v in FR._workers
            if (
                v.place is place
                or v.orders
                and v.orders[0].keyword == "gather"
                and (
                    v.orders[0].target is None
                    or v.orders[0].target.place is place
                )
            )
        ]
        if not nearby:
            reasons["no_nearby_workers"] = reasons.get("no_nearby_workers", 0) + 1
            continue
        if FR._square_has_finished_dropoff(place, "resource2"):
            reasons["finished_dropoff_here"] = reasons.get("finished_dropoff_here", 0) + 1
            continue
        if FR._dropoff_building_site_on_square(place, "resource2") is not None:
            reasons["site_on_square"] = reasons.get("site_on_square", 0) + 1
            continue
        if FR._adjacent_usable_dropoff(place, "resource2") is not None:
            reasons["adjacent_dropoff"] = reasons.get("adjacent_dropoff", 0) + 1
            continue
        wh = FR._best_warehouse(resource_type="resource2")
        if wh is None:
            reasons["no_warehouse_class"] = reasons.get("no_warehouse_class", 0) + 1
            continue
        if getattr(wh, "type_name", None) in set(FR._main_base_type_names()):
            reasons["wh_is_main_base"] = reasons.get("wh_is_main_base", 0) + 1
            continue
        if FR._dedicated_dropoff_at_cap(wh):
            reasons["dropoff_at_cap"] = reasons.get("dropoff_at_cap", 0) + 1
            continue
        cost = getattr(wh, "cost", None) or ()
        if FR.missing_resources(cost):
            reasons[f"missing_resources_wood{wood}"] = (
                reasons.get(f"missing_resources_wood{wood}", 0) + 1
            )
            continue
        if FR._warehouse_spend_blocked_by_wood_reserve(
            cost, stores=("resource2",)
        ):
            reasons["spend_blocked"] = reasons.get("spend_blocked", 0) + 1
            continue
        reasons["WOULD_BUILD"] = reasons.get("WOULD_BUILD", 0) + 1
    print(f"t={world.time // 60000:2d}m wood={wood:4d} {reasons}")
    sys.stdout.flush()
