"""AoE2 jl3: trace why a farm is (not) built."""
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
    from soundrts.worldclient import DirectClient, DummyClient
    from soundrts.worldplayercomputer import Computer
sys.argv = saved

logging.disable(logging.WARNING)
config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()

MAPNAME = sys.argv[1] if len(sys.argv) > 1 else "jl3.txt"
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 12
SEED = int(sys.argv[3]) if len(sys.argv) > 3 else 42
MAP = ROOT / "mods" / "aoe2" / "multi" / MAPNAME

world = World([], SEED)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * 1000)
world._build_map()


class _StubInterface:
    def queue_srv_event(self, *args, **kwargs):
        pass

    def __getattr__(self, name):
        return lambda *a, **k: None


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

_orig = Computer._ensure_resource_buildings


def patched(self, missing_indices):
    if self in comps:
        r = [round(x / 1000) for x in getattr(self, "resources", ())]
        why = []
        for i in missing_indices:
            rt = f"resource{i + 1}"
            for tn in self._resource_building_types(rt):
                t = rules.unit_class(tn)
                if t is None:
                    continue
                why.append(
                    f"{tn}:nb={self.future_nb([tn])}/tgt={self._target_resource_building_count(i)} "
                    f"miss={list(self.missing_resources(t.cost))} "
                    f"pastplan={self._would_spend_past_plan_building(t.cost, ignore_age_defer=True)} "
                    f"defer={self._should_defer_food_building_expansion(t.cost)}"
                )
        print(f"    [ensure res={r} missing={list(missing_indices)}] {' | '.join(why)}")
    return _orig(self, missing_indices)


Computer._ensure_resource_buildings = patched

last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 60000:
        continue
    last[0] = t
    print(f"===== t={t // 1000}s =====")
    for c in comps:
        farms = [
            (getattr(u, "resource_qty", 0) // 1000, getattr(u, "current_production_mode", None))
            for u in getattr(c, "units", ()) or ()
            if getattr(u, "type_name", "") == "farm"
        ]
        print(f"  {getattr(c, 'faction', '?'):>9} res={[round(x / 1000) for x in getattr(c, 'resources', ())][:3]} "
              f"farms={farms} reserve={c._plan_expensive_wood_reserve(ignore_age_defer=True)//1000} "
              f"foodbuild_w={c._food_building_wood_need()//1000} "
              f"recult_w={c._farm_recultivate_wood()//1000} "
              f"keep_lum={c._keep_lumberjacks()} "
              f"wood_cap={c._wood_gather_worker_cap(len(getattr(c,'_workers',()) or ()))} "
              f"age_needs_food={c._age_up_needs_food()} saving={c._saving_food_for_age()}")
