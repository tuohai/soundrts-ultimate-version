# -*- coding: utf-8 -*-
"""jl3: try policy variants for the dark-age save and report the milestones.

Variants (patched onto Computer for the run):
  base       -- no patch (current engine)
  grow       -- let the dark-age save keep training villagers (no villager hold)
  grow16     -- grow, and cap the dark-age villager count at 16
  nowoodhold -- grow + do not hold lumberjacks during the dark-age save

Reports, per AI: feudal click, first military unit, first *army* attack
(>= 3 soldiers alive at the moment of the order), and the peak soldier count.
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
VARIANT = sys.argv[1] if len(sys.argv) > 1 else "base"

# ---------------------------------------------------------------- patches
_orig_hold = Computer._should_hold_extra_workers
_orig_defer = Computer._defer_plan_get_token


def patched_hold(self, n_workers, worker_type):
    if VARIANT in ("grow", "grow16", "nowoodhold"):
        # Keep training villagers during the dark-age save: a villager costs
        # 50 food but generates far more than that over a game minute.
        if self._is_worker_type_name(worker_type):
            if VARIANT == "grow16" and n_workers >= 16:
                return True
            return False
    return _orig_hold(self, n_workers, worker_type)


def patched_defer(self, type_name, saving_for_feudal=False):
    if VARIANT in ("grow", "grow16", "nowoodhold"):
        if self._is_worker_type_name(type_name):
            if VARIANT == "grow16" and len(getattr(self, "_workers", ()) or ()) >= 16:
                return True
            return False
    return _orig_defer(self, type_name, saving_for_feudal=saving_for_feudal)


Computer._should_hold_extra_workers = patched_hold
Computer._defer_plan_get_token = patched_defer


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

feudal_at = {}
first_mil_at = {}
army_attack_at = {}
peak = {c.faction: 0 for c in comps}
mil_bld_at = {}

_orig_take = Creature.take_order


def patched_take(self, order, *a, **k):
    pl = getattr(self, "player", None)
    if pl in comps and order:
        kw = str(order[0])
        if kw == "advance" and len(order) > 1 and str(order[1]) == "feudal_age":
            feudal_at.setdefault(pl.faction, world.time)
        if kw == "train":
            what = str(order[1]) if len(order) > 1 else ""
            if what not in ("frank_villager", "peasant", "chinese_villager", "mongol_villager"):
                first_mil_at.setdefault(pl.faction, world.time)
        if kw == "attack":
            n_sold = sum(
                1
                for u in getattr(pl, "units", []) or []
                if isinstance(u, Soldier)
            )
            if n_sold >= 3:
                army_attack_at.setdefault(pl.faction, world.time)
    return _orig_take(self, order, *a, **k)


Creature.take_order = patched_take

LIMIT = 24 * 60 * 1000
while world.time < LIMIT:
    world.update()
    for c in comps:
        n = sum(1 for u in getattr(c, "units", []) or [] if isinstance(u, Soldier))
        if n > peak[c.faction]:
            peak[c.faction] = n
        if c.faction not in mil_bld_at:
            for u in getattr(c, "units", []) or []:
                tn = getattr(u, "type_name", None) or ""
                if "barracks" in tn or "archery" in tn or "stable" in tn:
                    mil_bld_at[c.faction] = world.time
                    break
    if all(f in feudal_at for f in peak) and all(f in army_attack_at for f in peak):
        break

print(f"=== VARIANT {VARIANT} ===")
for c in comps:
    f = c.faction
    r = list(getattr(c, "resources", []) or [])
    print(
        f"{f:9s} feudal={fmt(feudal_at[f]) if f in feudal_at else '  NEVER':>8s} "
        f"mil_bld={fmt(mil_bld_at[f]) if f in mil_bld_at else '  NEVER':>8s} "
        f"first_mil={fmt(first_mil_at[f]) if f in first_mil_at else '  NEVER':>8s} "
        f"army_atk={fmt(army_attack_at[f]) if f in army_attack_at else '  NEVER':>8s} "
        f"peak_soldiers={peak[f]} "
        f"food={r[2] // 1000 if len(r) > 2 else 0} "
        f"vils={len(getattr(c, '_workers', ()) or ())}"
    )
