"""AoE2 jl3: why is the farm spend blocked? Print each sub-condition."""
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
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 20
SEED = int(sys.argv[3]) if len(sys.argv) > 3 else 42
WHICH = int(sys.argv[4]) if len(sys.argv) > 4 else 1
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
players = list(world.players)
comps = [
    p for p in players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]
target = comps[WHICH]
print(f"watching {getattr(target, 'faction', '?')} line={target._line_nb}")
print("plan:")
for i, ln in enumerate(target._plan):
    print(f"  {i}: {ln}")

farm_cls = rules.unit_class("farm")
last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 120000:
        continue
    last[0] = t
    r = [round(x / 1000) for x in target.resources]
    pg, pw = target._plan_next_production_building_cost(ignore_age_defer=True)
    unlock_w = target._next_plan_phase_building_wood_need()
    trainer_w = target._owned_trainer_wood_need()
    print(f"t={t//1000:>4}s line={target._line_nb} res(g,w,f)={r[:3]} "
          f"pg={pg//1000} pw={pw//1000} unlock_w={unlock_w//1000} trainer_w={trainer_w//1000}")
    print(f"      age_up_needs_food={target._age_up_needs_food()} "
          f"has_startable={target._has_startable_plan_production_building()} "
          f"age_click_in_progress={target._age_click_in_progress()} "
          f"unlock_w={unlock_w//1000} "
          f"-> food_engine_veto_applies={target._age_up_needs_food() and not target._has_startable_plan_production_building() and not target._age_click_in_progress() and not unlock_w}")
    print(f"      pending_makers={[m.__name__ for m in target._pending_production_makers(ignore_age_defer=True)]} "
          f"farm_blocked={target._would_spend_past_plan_building(farm_cls.cost, ignore_age_defer=True)} "
          f"keep_farms={target._should_keep_farms_producing()}")
