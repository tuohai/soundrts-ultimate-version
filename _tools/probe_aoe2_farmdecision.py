# -*- coding: utf-8 -*-
"""AoE2 jl3: dump the farm-replant decision values inside a real game.

The farm dies when ``_idle_resource_buildings_produce`` computes
``steal_wood = _would_spend_past_plan_building(prod, ignore_age_defer=True)``
and clears the farm's ``auto`` mode.  This probe prints every input of
that decision so the conflict can be pinned exactly.
"""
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
    from soundrts.definitions import VIRTUAL_TIME_INTERVAL
    from soundrts.lib.resource import res
    from soundrts.world import World
    from soundrts.worldclient import DirectClient, DummyClient
    from soundrts.worldplayercomputer import Computer
sys.argv = saved

logging.disable(logging.WARNING)
config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()

MAPNAME = sys.argv[1] if len(sys.argv) > 1 else "jl3.txt"
MINUTES = float(sys.argv[2]) if len(sys.argv) > 2 else 8
SEED = int(sys.argv[3]) if len(sys.argv) > 3 else 42
MAP = ROOT / "mods" / "aoe2" / "multi" / MAPNAME


class _StubInterface:
    def queue_srv_event(self, *args, **kwargs):
        pass

    def __getattr__(self, name):
        return lambda *a, **k: None


world = World([], SEED)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * 1000)
world._build_map()

human = DirectClient("idle_human", None)
human.faction = "britons"
human.alliance = "1"
human.interface = _StubInterface()
clients = [human]
for faction, alliance in [("franks", "2"), ("britons", "3"), ("franks", "4")]:
    c = DummyClient("intermediate")
    c.faction = faction
    c.alliance = alliance
    clients.append(c)
world.populate_map(clients, random_starts=False, equivalents=True)

comps = [
    p
    for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]
names = {id(c): f"AI{i}" for i, c in enumerate(comps)}

_orig = Computer._idle_resource_buildings_produce


def patched(self):
    farms = [
        u
        for u in getattr(self, "units", ()) or ()
        if getattr(u, "auto_cultivate", 0)
    ]
    if farms:
        u = farms[0]
        prod = getattr(u, "production_cost", None) or (0, 60000, 0, 0)
        try:
            steal = self._would_spend_past_plan_building(prod, ignore_age_defer=True)
        except Exception as e:
            steal = f"ERR {e}"
        pg, pw = self._plan_next_production_building_cost(ignore_age_defer=True)
        print(
            f"  t={world.time//1000:>4}s {names.get(id(self),'?')} FARM "
            f"qty={getattr(u,'resource_qty',0)//1000} mode={getattr(u,'current_production_mode',None)} "
            f"steal={steal} pw={pw//1000} pg={pg//1000} "
            f"plan_wb={self._plan_wood_building_cost(ignore_age_defer=True)//1000} "
            f"unlock={self._next_plan_phase_building_wood_need()//1000} "
            f"wood={self.resources[1]//1000} food={self.resources[2]//1000} "
            f"ageup_food={self._age_up_needs_food()} saving={self._saving_food_for_age()} "
            f"keep_farms={self._should_keep_farms_producing()} "
            f"recult={self._farm_recultivate_wood()//1000} "
            f"food_bld={self._food_building_wood_need()//1000} "
            f"chain={self._food_provider_chain_wood()//1000} "
            f"line={self._line_nb} plan={self._plan[self._line_nb] if self._plan else None}"
        )
    return _orig(self)


Computer._idle_resource_buildings_produce = patched

for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
