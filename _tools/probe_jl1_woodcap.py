"""jl1 probe: does the dark-age wood cap (2 vs 3+) decide the feudal click?

Runs the exact headless jl1 scenario of
soundrts/tests/test_ai_aoe2_dark_age_eco.py::test_jl1_intermediate_builds_mill_and_clicks_feudal
with the wood cap monkeypatched, and reports the feudal click time for each
variant.  Nothing in the worktree is modified.
"""
from __future__ import annotations

import os
import sys
import warnings
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

saved = sys.argv
sys.argv = [saved[0] if saved else "probe"]
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    from soundrts import config
    from soundrts.definitions import VIRTUAL_TIME_INTERVAL, rules
    from soundrts.lib.nofloat import PRECISION as P
    from soundrts.lib.resource import res
    from soundrts.world import World
    from soundrts.worldclient import DummyClient
    from soundrts.worldplayercomputer import Computer
    from soundrts.worldunit import BuildingSite
sys.argv = saved

JL1 = ROOT / "mods" / "aoe2" / "multi" / "jl1.txt"

ORIG_CAP = Computer._wood_gather_worker_cap


def make_cap(frozen):
    def _cap(self, n_workers):
        if frozen and self._before_first_expensive_food_age():
            return 2
        return ORIG_CAP(self, n_workers)

    return _cap


def _type_names(player):
    names = []
    for u in list(getattr(player, "units", []) or []):
        if isinstance(u, BuildingSite):
            t = getattr(u, "type", None)
            names.append(
                getattr(t, "__name__", None) or getattr(t, "type_name", None) or "site"
            )
        else:
            names.append(getattr(u, "type_name", "?"))
    return names


def _has_feudal(c):
    for u in list(getattr(c, "units", []) or []):
        for o in list(getattr(u, "orders", []) or []):
            if getattr(o, "keyword", None) != "advance":
                continue
            t = getattr(o, "type", None)
            tn = getattr(t, "__name__", None) or getattr(t, "type_name", None)
            if tn == "feudal_age":
                return True
    return False


def run(frozen):
    Computer._wood_gather_worker_cap = make_cap(frozen)
    config.mods = "aoe2"
    res.set_mods("aoe2")
    res.load_rules_and_ai()
    text = JL1.read_text(encoding="utf-8")
    world = World([], 42)
    world._parse_map(text)
    world.square_width = int(world.square_width * P)
    world._build_map()
    p1 = DummyClient("intermediate")
    p1.faction = "britons"
    p1.alliance = "1"
    p2 = DummyClient("intermediate")
    p2.faction = "franks"
    p2.alliance = "2"
    world.populate_map([p1, p2], random_starts=False, equivalents=True)
    comps = [
        p
        for p in world.players
        if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
    ]
    mill_at = None
    feudal_at = None
    ticks = int((12 * 60 * 1000) / VIRTUAL_TIME_INTERVAL)
    millish = ("mill", "frank_mill")
    for _ in range(ticks):
        world.update()
        for c in comps:
            names = _type_names(c)
            if mill_at is None and any(n in millish or n == "farm" for n in names):
                mill_at = world.time
        if feudal_at is None and any(_has_feudal(c) for c in comps):
            feudal_at = world.time
        if mill_at is not None and feudal_at is not None:
            break
    return mill_at, feudal_at


try:
    for frozen in (False, True):
        mill_at, feudal_at = run(frozen)
        label = "wood cap FROZEN at 2" if frozen else "wood cap = current (3+)"
        print(
            f"{label:28s} mill_at={mill_at} feudal_at={feudal_at} "
            f"feudal_min={None if feudal_at is None else round(feudal_at / 60000, 2)}"
        )
finally:
    Computer._wood_gather_worker_cap = ORIG_CAP
