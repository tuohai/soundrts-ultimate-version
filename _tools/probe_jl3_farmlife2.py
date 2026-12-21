# -*- coding: utf-8 -*-
"""jl3: track the farm lifecycle — built, filled, drained, recultivating."""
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
TARGET = [c for c in comps if c.faction == "franks"][0]

prev_state = {}
MINUTE = 60 * 1000
next_mark = 2 * MINUTE
prev_food = 0
while world.time < 15 * MINUTE:
    world.update()
    if world.time >= next_mark:
        m = next_mark // MINUTE
        r = list(getattr(TARGET, "resources", []) or [])
        food = r[2] // 1000 if len(r) > 2 else 0
        wood = r[1] // 1000 if len(r) > 1 else 0
        farms = [
            u
            for u in getattr(TARGET, "units", []) or []
            if getattr(u, "type_name", None) == "farm"
        ]
        rows = []
        for f in farms:
            key = f.id
            st = (
                getattr(f, "resource_qty", 0) // 1000,
                getattr(f, "current_production_mode", None),
                getattr(f, "is_producing", False),
                bool(getattr(f, "orders", None)),
            )
            prev = prev_state.get(key)
            changed = "" if prev == st else " *"
            prev_state[key] = st
            rows.append(f"{st[0]:3d}/{st[1]}/p{int(st[2])}/o{int(st[3])}{changed}")
        print(
            f"{m:2d}m food={food:4d}({food - prev_food:+d}) wood={wood:3d} "
            f"farms={len(farms)} | " + " ".join(rows)
        )
        prev_food = food
        next_mark += MINUTE
        sys.stdout.flush()
