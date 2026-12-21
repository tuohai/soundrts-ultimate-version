"""AoE2 jl3: trace one AI's farms — why do they end up qty=0 / mode=None?

Hooks the farm's ``current_production_mode`` writes and the AI's cultivate
orders so we can see who kills a farm.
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
    from soundrts.worldunit.worldcreature import Building

sys.argv = saved

logging.disable(logging.WARNING)
config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()

MAPNAME = sys.argv[1] if len(sys.argv) > 1 else "jl3.txt"
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 10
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
target_ai = comps[0]
print(f"map={MAPNAME} seed={SEED} minutes={MINUTES} comps={len(comps)}")

farm_ids = set()


def _is_farm(u):
    return getattr(u, "type_name", "") == "farm" and getattr(u, "player", None) is target_ai


# --- hook mode writes on farm instances ---
def _hook_farm(u):
    if id(u) in farm_ids:
        return
    farm_ids.add(id(u))
    cls = type(u)

    class _FarmProbe(type(u)):
        pass

    # patch per-instance via __setattr__ trick: use a property on the class
    # is shared, so instead track via __setattr__ wrapper on instance dict
    try:
        u.__dict__["_probe_mode"] = None
    except Exception:
        pass


# Patch the class-level attribute with a descriptor that logs transitions.
_orig_mode_cls = getattr(Building, "current_production_mode", None)


class _ModeLog:
    pass


# Simpler: wrap take_order on farms to log cultivate orders.
from soundrts.worldunit.worldcreature import Creature

_orig_take = Creature.take_order


def take_order(self, order, *a, **k):
    if _is_farm(self):
        try:
            import traceback

            stack = [
                f"{f.filename.split(chr(92))[-1]}:{f.lineno}:{f.name}"
                for f in traceback.extract_stack()[-6:-1]
            ]
            print(
                f"  FARM ORDER t={world.time//1000} {order} "
                f"mode_before={getattr(self,'current_production_mode',None)!r} "
                f"stack={stack}"
            )
        except Exception:
            pass
    return _orig_take(self, order, *a, **k)


Creature.take_order = take_order

# Log when the AI decides NOT to cultivate.
_orig_idle = Computer._idle_resource_buildings_produce


def idle(self):
    if self is target_ai:
        for u in self.units:
            if not _is_farm(u):
                continue
            if getattr(u, "current_production_mode", None) == "auto":
                continue
            if getattr(u, "resource_qty", 0) > 0:
                continue
            if getattr(u, "is_producing", False) or u.orders:
                print(
                    f"  SKIP-CULTIVATE t={world.time//1000} producing="
                    f"{getattr(u,'is_producing',False)} orders="
                    f"{[o.keyword for o in (u.orders or ())]} "
                    f"afford={self._can_afford_production_cost(u)}"
                )
    return _orig_idle(self)


Computer._idle_resource_buildings_produce = idle

last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 20000:
        continue
    last[0] = t
    farms = [
        (
            getattr(u, "resource_qty", 0) // 1000,
            getattr(u, "current_production_mode", None),
            getattr(u, "is_producing", False),
            [o.keyword for o in (getattr(u, "orders", None) or ())],
            getattr(u, "_user_manually_stopped", None),
        )
        for u in target_ai.units
        if _is_farm(u)
    ]
    r = target_ai.resources
    print(f"t={t//1000:5d} wood={r[1]//1000:4d} food={r[2]//1000:4d} farms={farms}")
