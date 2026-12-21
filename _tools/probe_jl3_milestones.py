# -*- coding: utf-8 -*-
"""jl3: the three milestones the player cares about.

For every intermediate AI: when does it click feudal_age, when does it
train its first military unit, and when does it launch its first attack?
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
    from soundrts.worldunit import Creature, Soldier

sys.argv = saved

MAP = ROOT / "mods" / "aoe2" / "multi" / "jl3.txt"


class _StubInterface:
    def queue_srv_event(self, *a, **k):
        pass

    def __getattr__(self, n):
        return lambda *a, **k: None


def fmt(ms):
    return f"{int(ms // 60000)}m{int(ms % 60000 // 1000):02d}s"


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

# --- milestone trackers -------------------------------------------------
feudal_at = {}
first_mil_at = {}
first_attack_at = {}
mil_count = {c.faction: 0 for c in comps}

_orig_take = Creature.take_order


def patched_take(self, order, *a, **k):
    pl = getattr(self, "player", None)
    if pl in comps and order:
        kw = str(order[0])
        if kw in ("train", "advance"):
            what = str(order[1]) if len(order) > 1 else ""
            if kw == "advance" and what == "feudal_age":
                feudal_at.setdefault(pl.faction, world.time)
            if kw == "train" and what not in ("frank_villager",):
                first_mil_at.setdefault(pl.faction, world.time)
        if kw == "attack":
            first_attack_at.setdefault(pl.faction, world.time)
    return _orig_take(self, order, *a, **k)


Creature.take_order = patched_take

LIMIT = 26 * 60 * 1000
while world.time < LIMIT:
    world.update()
    for c in comps:
        n = sum(
            1
            for u in getattr(c, "units", []) or []
            if isinstance(u, Soldier)
        )
        mil_count[c.faction] = n
    if all(f in feudal_at for f in mil_count) and all(
        f in first_attack_at for f in mil_count
    ):
        break

print("=== MILESTONES ===")
for c in comps:
    f = c.faction
    print(
        f"{f:9s} feudal={fmt(feudal_at[f]) if f in feudal_at else '  NEVER':>8s}  "
        f"first_mil={fmt(first_mil_at[f]) if f in first_mil_at else '  NEVER':>8s}  "
        f"first_attack={fmt(first_attack_at[f]) if f in first_attack_at else '  NEVER':>8s}  "
        f"soldiers={mil_count[f]}  "
        f"food={list(getattr(c,'resources',[]) or [])[2]//1000 if len(getattr(c,'resources',[]) or [])>2 else 0}"
    )
