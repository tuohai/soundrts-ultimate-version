"""AoE2 jl3: hypothetical — what if the farm spend were not blocked?

Monkeypatches ``_would_spend_past_plan_building`` so the farm (60 wood) is
never blocked by the 175-wood barracks reserve, then reports how fast the AI
reaches feudal / trains units.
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
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 20
SEED = int(sys.argv[3]) if len(sys.argv) > 3 else 42
WHICH = int(sys.argv[4]) if len(sys.argv) > 4 else 1
MAP = ROOT / "mods" / "aoe2" / "multi" / MAPNAME

# --- hypothesis patch: never block a food-engine spend on the military reserve
_orig_wsppb = Computer._would_spend_past_plan_building


def _patched(self, spend_cost, ignore_age_defer=False):
    cost = spend_cost or ()
    wood = cost[1] if len(cost) > 1 else 0
    if wood == 60000:  # AoE2 farm
        return False
    return _orig_wsppb(self, spend_cost, ignore_age_defer=ignore_age_defer)


Computer._would_spend_past_plan_building = _patched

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

last = [0]
prev = [None]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 60000:
        continue
    last[0] = t
    r = [round(x / 1000) for x in target.resources]
    farms = [u for u in target.units if getattr(u, "type_name", "") == "farm"]
    farm_info = [(getattr(u, "resource_qty", 0), getattr(u, "current_production_mode", None)) for u in farms]
    blds = sorted(
        getattr(u, "type_name", "?")
        for u in target.units
        if getattr(u, "is_a_building", False)
    )
    soldiers = [
        getattr(u, "type_name", "?")
        for u in target.units
        if getattr(u, "type_name", "") in
        ("militia", "aoe_archer", "scout_cavalry", "spearman")
    ]
    print(f"t={t//1000:>4}s line={target._line_nb} res(g,w,f)={r[:3]} farms={farm_info} "
          f"bld={blds} sol={soldiers} upg={list(getattr(target,'upgrades',()) or ())}")
    print(f"      idle_fighters={len(getattr(target,'_idle_fighters',()) or ())} "
          f"keep_lumberjacks={target._keep_lumberjacks()} "
          f"dark_food>wood={target._dark_age_food_outranks_wood()} "
          f"mc={target.nb('mining_camp')} lm={target.nb('lumbermill')}")
