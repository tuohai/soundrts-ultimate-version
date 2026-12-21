"""AoE2 jl3: why does the barracks pending-maker vanish at the line 7 -> 8 step?"""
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
    from soundrts.worldrequirements import (
        parse_requirement_clauses,
        requirements_satisfied,
    )

sys.argv = saved

logging.disable(logging.WARNING)
config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()

MAPNAME = sys.argv[1] if len(sys.argv) > 1 else "jl3.txt"
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 5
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
target = comps[-1]

print("militia reqs:", getattr(rules.unit_class("militia"), "requirements", None))
print("militia makers:", rules.get_makers("militia")[:3], "...")
print("barracks reqs:", getattr(rules.unit_class("barracks"), "requirements", None))
print("scout_cavalry reqs:", getattr(rules.unit_class("scout_cavalry"), "requirements", None))
print("stables reqs:", getattr(rules.unit_class("stables"), "requirements", None))
print("archery_range reqs:", getattr(rules.unit_class("archery_range"), "requirements", None))
print()

_seen_line = [None]


def dump(self):
    line = self._line_nb
    if line == _seen_line[0]:
        return
    _seen_line[0] = line
    print(f"=== t={world.time//1000}s line={line} res={[round(x/1000) for x in self.resources]}")
    print("  plan line text:", self._plan[line] if line < len(self._plan) else None)
    names = list(self._iter_plan_production_type_names())
    print("  plan_prod_names:", names)
    print("  current get types:", list(self._iter_current_get_line_types()))
    print("  lookahead get types:", list(self._iter_lookahead_get_line_types(extra_gets=2)))
    print("  saving_food_for_age:", self._saving_food_for_age())
    print("  age_click_in_progress:", self._age_click_in_progress())
    for name in names:
        print(f"  --- name={name} worker={self._is_worker_type_name(name)} "
              f"unmet_phases(self)={self._unmet_phase_names_for_type(name)} "
              f"unmet_phases(nomakers)={self._unmet_phase_names_for_type(name, include_makers=False)} "
              f"nb={self.nb(name)}")
        for maker in rules.get_makers(name) or ():
            mc = rules.unit_class(maker)
            if mc is None:
                continue
            if not getattr(mc, "is_a_building", False):
                continue
            reqs = getattr(mc, "requirements", ()) or ()
            print(f"      maker={maker} cost={getattr(mc,'cost',None)} "
                  f"reqs={reqs} satisfied={requirements_satisfied(self, reqs)} "
                  f"nb={self.nb(maker)} future={self.future_nb(maker)} "
                  f"phases={[c[1] for c in parse_requirement_clauses(reqs) if c[0]=='has']}")
    print("  pending_makers(ig):", [getattr(m, "type_name", m) for m in self._pending_production_makers(ignore_age_defer=True)])
    print("  pending_makers(noig):", [getattr(m, "type_name", m) for m in self._pending_production_makers(ignore_age_defer=False)])
    print("  plan_wood_cost:", self._plan_wood_building_cost(ignore_age_defer=True))
    print("  expensive_reserve:", self._plan_expensive_wood_reserve(ignore_age_defer=True))
    print("  keep_lj:", self._keep_lumberjacks())


_orig = Computer._idle_resource_buildings_produce


def idle(self):
    if self is target:
        dump(self)
    return _orig(self)


Computer._idle_resource_buildings_produce = idle

for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
