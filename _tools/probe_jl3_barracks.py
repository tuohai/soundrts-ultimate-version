# -*- coding: utf-8 -*-
"""jl3: why is the barracks (175 wood) never built after feudal?

Instruments Computer.get / Computer._get / build_or_train_or_upgradeto_or_summon
for the barracks-related type names and prints the decision path.
"""
from __future__ import annotations

import logging
import os
import sys
import traceback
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

INTEREST = ("barracks", "frank_barracks", "militia", "archery_range", "frank_archery")

trace = []
_orig_get = Computer.get


def patched_get(self, nb, type):
    if self is TARGET:
        tn = type if isinstance(type, str) else getattr(type, "__name__", None)
        if tn in INTEREST:
            r = list(getattr(self, "resources", []) or [])
            res_txt = f"w={r[1]//1000 if len(r)>1 else 0} f={r[2]//1000 if len(r)>2 else 0}"
            trace.append(
                f"get({nb},{tn}) line={self._line_nb} {res_txt} "
                f"defer={self._defer_plan_get_token(tn, saving_for_feudal=self._saving_food_for_age())}"
            )
    return _orig_get(self, nb, type)


Computer.get = patched_get

_orig_bt = Computer.build_or_train_or_upgradeto_or_summon


def patched_bt(self, type, nb=1, *a, **k):
    if self is TARGET:
        tn = getattr(type, "__name__", None) or str(type)
        if tn in INTEREST:
            r = list(getattr(self, "resources", []) or [])
            trace.append(
                f"  build_or_train({tn}, {nb}) line={self._line_nb} "
                f"w={r[1]//1000 if len(r)>1 else 0} f={r[2]//1000 if len(r)>2 else 0}"
            )
    return _orig_bt(self, type, nb, *a, **k)


Computer.build_or_train_or_upgradeto_or_summon = patched_bt

_orig_defer = Computer._defer_plan_get_token


def patched_defer(self, tn, saving_for_feudal=False):
    r = _orig_defer(self, tn, saving_for_feudal=saving_for_feudal)
    if self is TARGET and tn in INTEREST and r:
        trace.append(f"  DEFER {tn} (saving_for_feudal={saving_for_feudal})")
    return r


Computer._defer_plan_get_token = patched_defer

while world.time < 20 * 60 * 1000:
    world.update()
    if world.time > 19 * 60 * 1000:
        break

print("=== last 40 trace lines ===")
for line in trace[-40:]:
    print(line)
print(f"\n=== total trace lines: {len(trace)}")
r = list(getattr(TARGET, "resources", []) or [])
print(
    f"final: wood={r[1]//1000 if len(r)>1 else 0} food={r[2]//1000 if len(r)>2 else 0} "
    f"up={sorted(getattr(TARGET, 'upgrades', []) or [])} line={TARGET._line_nb}"
)
print("units:", [getattr(u, "type_name", "?") for u in getattr(TARGET, "units", []) or []])
