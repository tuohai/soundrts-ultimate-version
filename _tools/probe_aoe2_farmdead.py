"""AoE2 jl3: why are the farms dead?

Every 30s, for each intermediate AI: wood/food, per-farm (qty, mode), and the
exact predicates that gate a farm recultivation (60 wood).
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

farm_t = rules.unit_class("farm")
farm_cost = getattr(farm_t, "production_cost", None) or farm_t.cost

last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 30000:
        continue
    last[0] = t
    for c in comps:
        r = getattr(c, "resources", None) or ()
        wood = r[1] if len(r) > 1 else 0
        food = r[2] if len(r) > 2 else 0
        farms = []
        for u in getattr(c, "units", ()) or ():
            if getattr(u, "type_name", "") != "farm":
                continue
            farms.append(
                (
                    getattr(u, "resource_qty", 0),
                    getattr(u, "current_production_mode", None),
                    getattr(u, "is_producing", False),
                    bool(getattr(u, "orders", None)),
                )
            )
        try:
            steal = c._would_spend_past_plan_building(farm_cost, ignore_age_defer=True)
        except Exception as e:
            steal = f"ERR {e}"
        try:
            afford = c._can_afford_production_cost(farm_t)
        except Exception as e:
            afford = f"ERR {e}"
        try:
            allowed = c._farm_engine_spend_is_allowed(farm_cost[1])
        except Exception as e:
            allowed = f"ERR {e}"
        try:
            saving = c._saving_food_for_age()
        except Exception as e:
            saving = f"ERR {e}"
        try:
            reserve = c._plan_expensive_wood_reserve(ignore_age_defer=True)
        except Exception as e:
            reserve = f"ERR {e}"
        try:
            pending = [m.__name__ for m in c._pending_production_makers(ignore_age_defer=True)]
        except Exception as e:
            pending = f"ERR {e}"
        try:
            keep = c._should_keep_farms_producing()
        except Exception as e:
            keep = f"ERR {e}"
        print(
            f"t={t // 1000:5d} {getattr(c, 'faction', '?'):>8} "
            f"wood={wood // 1000:4d} food={food // 1000:4d} "
            f"farms={farms}\n"
            f"        steal={steal} afford={afford} allowed={allowed} saving={saving} "
            f"reserve={reserve // 1000 if isinstance(reserve, int) else reserve} "
            f"pending={pending} keep={keep}"
        )
