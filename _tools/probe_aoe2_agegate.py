"""AoE2 jl3: why does the AI never click the feudal age?

Prints, for every intermediate AI: the plan lines, the unmet phase names
(current + lookahead), whether the phase should be clicked, the age cost,
and the food/wood state that gates it.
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
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 8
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
print(f"map={MAPNAME} seed={SEED} minutes={MINUTES} comps={len(comps)}")

fc = rules.unit_class("feudal_age")
print("feudal_age cost=", getattr(fc, "cost", None), "pop=", getattr(fc, "population_cost", None))
print("feudal_age requirements=", getattr(fc, "requirements", None))
print("phase_saves_food(feudal_age)=", rules and None)


def d(x):
    return round(x / 1000) if isinstance(x, (int, float)) else x


last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 120000:
        continue
    last[0] = t
    print(f"===== t={t // 1000}s =====")
    for c in comps:
        plan = getattr(c, "_plan", None) or ()
        res = [d(x) for x in getattr(c, "resources", ())]
        cur = c._plan_unmet_phase_names(lookahead=False)
        la = c._plan_unmet_phase_names(lookahead=True)
        click = c._should_click_plan_phase()
        needs_food = c._age_up_needs_food()
        saving = c._saving_food_for_age()
        age_missing = sorted(c._age_up_missing_resource_types())
        before = c._before_first_expensive_food_age()
        print(f"  {getattr(c, 'faction', '?'):>9} line={c._line_nb} res={res}")
        print(f"      plan={plan}")
        print(f"      cur_phases={cur} look_phases={la} should_click={click}")
        print(f"      needs_food={needs_food} saving={saving} age_missing={age_missing} "
              f"before_exp_food_age={before}")
        print(f"      age_click_in_progress={c._age_click_in_progress()} "
              f"upgrades={sorted(getattr(c, 'upgrades', ()) or ())}")
