"""AoE2 jl3: inspect the wood-reserve / pending-maker computation for one AI."""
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
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 4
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

print("plan:", getattr(target, "_plan", None))
print("makers of militia:", rules.get_makers("militia"))
print("makers of scout_cavalry:", rules.get_makers("scout_cavalry"))
for m in rules.get_makers("militia") or ():
    mc = rules.unit_class(m)
    print("  ", m, "cost=", getattr(mc, "cost", None), "reqs=", getattr(mc, "requirements", None))

last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 60000:
        continue
    last[0] = t
    if target is not comps[-1]:
        continue
    print(f"--- t={t//1000}s line={target._line_nb} "
          f"res={[round(x/1000) for x in target.resources]}")
    print("   unmet phases(lookahead)=", target._plan_unmet_phase_names(lookahead=True))
    print("   saves_food=", [target._phase_saves_food(p) for p in target._plan_unmet_phase_names(lookahead=True)])
    print("   plan_prod_names=", target._iter_plan_production_type_names())
    print("   startable_later=", list(target._iter_startable_later_get_line_types()))
    print("   pending_makers(ig)=", [getattr(m, "type_name", m) for m in target._pending_production_makers(ignore_age_defer=True)])
    print("   plan_wood_cost=", target._plan_wood_building_cost(ignore_age_defer=True))
    print("   expensive_reserve=", target._plan_expensive_wood_reserve(ignore_age_defer=True))
    print("   keep_lj=", target._keep_lumberjacks())
    print("   age_up_needs_food=", target._age_up_needs_food())
    print("   has_startable_plan_bld=", target._has_startable_plan_production_building())
    print("   saving_food_for_age=", target._saving_food_for_age())
    print("   current get types=", list(target._iter_current_get_line_types()))
    print("   lookahead get types=", list(target._iter_lookahead_get_line_types(extra_gets=2)))
