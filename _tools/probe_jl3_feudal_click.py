"""AoE2 jl3: why does the intermediate AI not click feudal_age?

The AIs bank 370-430 food (the feudal click costs 500) but never research
it.  This probe dumps the age-click decision predicates every 30 s.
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

MAP = ROOT / "mods" / "aoe2" / "multi" / "jl3.txt"
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 20

world = World([], 42)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * 1000)
world._build_map()


class _StubInterface:
    def queue_srv_event(self, *a, **k):
        pass

    def __getattr__(self, name):
        return lambda *a, **k: None


human = DirectClient("idle_human", None)
human.faction = "britons"
human.alliance = "1"
human.interface = _StubInterface()
clients = [human]
for faction, alliance in [("franks", "2"), ("britons", "3")]:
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

feudal = rules.unit_class("feudal_age")
print("feudal_age cost:", feudal.cost)

last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 60000:
        continue
    last[0] = t
    for c in comps:
        res_ = list(getattr(c, "resources", ()) or ())
        try:
            phases = c._plan_unmet_phase_names(lookahead=True)
            cur_phases = c._plan_unmet_phase_names(lookahead=False)
            should = c._should_click_plan_phase()
            before = c._before_first_expensive_food_age()
            saving = c._saving_food_for_age()
            need_food = c._age_up_needs_food()
            missing = c.missing_resources(feudal.cost)
            inprod = c._phase_advance_in_progress("feudal_age")
        except Exception as exc:
            phases = cur_phases = should = before = saving = need_food = "-"
            missing = inprod = f"EXC {exc}"
        print(
            f"t={t//1000:5d}s {getattr(c,'faction','?'):>8} line={c._line_nb:3d} "
            f"res={[round(x/1000) for x in res_[:3]]} "
            f"phases={phases} cur={cur_phases} should={should} before={before} "
            f"saving={saving} needfood={need_food} inprog={inprod} missing={missing}"
        )
    print()
