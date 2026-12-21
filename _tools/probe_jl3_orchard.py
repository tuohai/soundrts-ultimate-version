# -*- coding: utf-8 -*-
"""jl3: is the orchard (berry bush) reachable, and why is the AI not using it?"""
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
    from soundrts.worldresource import Deposit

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

print("=== ALL orchard deposits on the map ===")
orchards = []
for u in world.objects:
    if isinstance(u, Deposit) and getattr(u, "type_name", None) == "orchard":
        orchards.append(u)
for o in orchards:
    print(f"    orchard at ({o.place.x},{o.place.y}) qty={o.qty}")

for c in comps:
    tc = None
    for u in getattr(c, "units", []) or []:
        if getattr(u, "type_name", None) in ("town_center", "frank_town_center"):
            tc = u
            break
    print(f"\n=== {c.faction} (TC at {tc.place.x if tc else '?'}) ===")
    # What does the AI perceive?
    perc_orch = [
        o
        for o in getattr(c, "perception", set())
        if isinstance(o, Deposit) and getattr(o, "type_name", None) == "orchard"
    ]
    mem_orch = [
        o
        for o in getattr(c, "memory", set())
        if isinstance(o, Deposit) and getattr(o, "type_name", None) == "orchard"
    ]
    print(f"    perception orchards={len(perc_orch)} memory orchards={len(mem_orch)}")
    for o in (perc_orch + mem_orch):
        d = None
        if tc is not None:
            d = ((o.place.x - tc.place.x) ** 2 + (o.place.y - tc.place.y) ** 2) ** 0.5
        ok = c._gather_target_ok(o)
        print(
            f"      ({o.place.x},{o.place.y}) qty={o.qty} dist_to_tc={d if d is None else round(d,1)} "
            f"gather_ok={ok}"
        )
    # What would _choose_gather_target pick for food?
    w = (getattr(c, "_workers", None) or [None])[0]
    if w is not None:
        t = c._choose_gather_target(w, resource_indices=[2])
        print(f"    _choose_gather_target(food) -> {getattr(t,'type_name',None)} at "
              f"{getattr(getattr(t,'place',None),'x',None)} "
              f"qty={getattr(t,'qty',getattr(t,'resource_qty',None))}")
        print(f"    need_ratio(food)={c._resource_need_ratio(2)}")
