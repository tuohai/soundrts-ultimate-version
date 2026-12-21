# -*- coding: utf-8 -*-
"""AoE2 jl3: why are the get-line tokens deferred?"""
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
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 22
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

orig_defer = Computer._defer_plan_get_token


def defer(self, type_name, saving_for_feudal=False):
    if self is c:
        r = orig_defer(self, type_name, saving_for_feudal)
        if r:
            print(
                f"  t={self.world.time//1000}s DEFER {type_name} "
                f"saving={saving_for_feudal} "
                f"unmet={self._unmet_phase_names_for_type(type_name, include_makers=False)} "
                f"res={[round(x/1000) for x in (self.resources or ())][:3]} "
                f"nb_militia={self.nb('militia')} nb_archer={self.nb('aoe_archer')}"
            )
        return r
    return orig_defer(self, type_name, saving_for_feudal)


Computer._defer_plan_get_token = defer

orig_get = Computer.get


def get(self, n, w):
    if self is c:
        print(f"  t={self.world.time//1000}s GET {n} {w} res={[round(x/1000) for x in (self.resources or ())][:3]}")
    return orig_get(self, n, w)


Computer.get = get

last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 120000:
        continue
    last[0] = t
    r = list(getattr(c, "resources", []) or [])
    units = list(getattr(c, "units", ()) or ())
    print(
        f"t={t//1000}s res={[round(x/1000) for x in r[:3]]} line={c._line_nb} "
        f"upg={list(getattr(c,'upgrades',()) or ())} "
        f"bld={sorted(getattr(u,'type_name','?') for u in units if getattr(u,'is_a_building',False))} "
        f"army={sorted(getattr(u,'type_name','?') for u in units if not getattr(u,'is_a_building',False))}"
    )
