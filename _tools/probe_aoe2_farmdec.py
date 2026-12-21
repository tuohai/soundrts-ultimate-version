# -*- coding: utf-8 -*-
"""AoE2 jl3: why do the farms not produce?"""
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
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 12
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

orig_idle = Computer._idle_resource_buildings_produce
orig_take = None


def idle(self):
    if self is not c:
        return orig_idle(self)
    res = getattr(self, "resources", None) or ()
    wood = res[1] if len(res) > 1 else 0
    keep = self._should_keep_farms_producing()
    for u in list(getattr(self, "units", ()) or ()):
        if getattr(u, "type_name", "") != "farm":
            continue
        prod = getattr(u, "production_cost", None) or ()
        steal = self._would_spend_past_plan_building(prod, ignore_age_defer=True)
        afford = self._can_afford_production_cost(u)
        print(
            f"  t={self.world.time//1000}s farm qty={getattr(u,'resource_qty',0)//1000} "
            f"mode={getattr(u,'current_production_mode',None)} "
            f"prod={getattr(u,'is_producing',False)} orders={len(getattr(u,'orders',()) or ())} "
            f"wood={wood//1000} keep={keep} steal={steal} afford={afford}"
        )
    return orig_idle(self)


Computer._idle_resource_buildings_produce = idle

last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 60000:
        continue
    last[0] = t
    r = list(getattr(c, "resources", []) or [])
    print(f"t={t//1000}s res={[round(x/1000) for x in r[:3]]}")
