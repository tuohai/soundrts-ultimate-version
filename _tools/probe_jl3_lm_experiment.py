# -*- coding: utf-8 -*-
"""jl3: decisive experiment — does a lumbermill actually fix the wood rate?

Run the jl3 game twice:
  A) the AI as it is
  B) the AI with a lumbermill pre-placed next to the wood deposit

and compare the wood income.  If B is not much faster, the lumbermill is
not the answer and the fix has to be somewhere else.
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


def run(with_lumbermill: bool):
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
    CN = [c for c in comps if c.faction == "chinese"][0]

    if with_lumbermill:
        # Find the nearest wood deposit and drop a lumbermill right next to it.
        from soundrts.definitions import rules as _rules

        best = None
        best_d = None
        for o in CN.perception.union(CN.memory):
            if getattr(o, "resource_type", None) != "resource2":
                continue
            if getattr(o, "qty", 0) <= 0:
                continue
            p = o.place
            home = CN._workers[0].place if CN._workers else None
            if home is None:
                continue
            d = ((home.x - p.x) ** 2 + (home.y - p.y) ** 2) ** 0.5
            if best_d is None or d < best_d:
                best_d = d
                best = o
        if best is None:
            print("no wood deposit found")
            return
        print(f"placing lumbermill near deposit at dist {best_d / PRECISION:.1f}")
        # Use the AI's own placement helper.
        from soundrts.worldplayercomputer_sc_build import choose_build_target

        cls = _rules.unit_class("lumbermill")
        target = choose_build_target(CN, cls, starting_place=best.place)
        if target is None:
            print("no lumbermill site found")
            return
        print(f"  site: {target}")
        # Spawn it directly.
        from soundrts.worldbuilding import Building

        b = Building(CN, cls, target.place, target.x, target.y)
        CN.units.append(b)
        b.place = target.place
        print(f"  placed lumbermill at {target.place.id}")

    prev = {}
    last = -1
    rows = []
    while world.time < 10 * 60 * 1000:
        world.update()
        if world.time - last < 60 * 1000:
            continue
        last = world.time
        r = list(getattr(CN, "resources", []) or [])
        wood = r[1] // 1000 if len(r) > 1 else 0
        food = r[2] // 1000 if len(r) > 2 else 0
        p = prev.get("w", wood)
        prev["w"] = wood
        ww = sum(
            1
            for u in getattr(CN, "_workers", ()) or ()
            for o in (getattr(u, "orders", None) or ())
            if getattr(o, "keyword", None) == "gather"
            and getattr(getattr(o, "target", None), "resource_type", None) == "resource2"
        )
        blds = sorted(
            {
                getattr(u, "type_name", "?")
                for u in getattr(CN, "units", ()) or ()
                if getattr(u, "is_a_building", False)
            }
        )
        rows.append(
            f"t={world.time // 60000:2d}m wood={wood:4d} (+{wood - p:+3d}) "
            f"food={food:4d} ww={ww} blds={blds}"
        )
    print(f"=== {'WITH lumbermill' if with_lumbermill else 'WITHOUT lumbermill'} ===")
    for row in rows:
        print("  " + row)


run(False)
print()
run(True)
