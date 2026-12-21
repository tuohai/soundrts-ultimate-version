"""AoE2 jl3: inspect farm state + cultivate-wood bookkeeping."""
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
target = comps[-1]

_orig_idle = Computer._idle_resource_buildings_produce
_calls = []


def idle(self):
    if self is target:
        _calls.append(
            (
                world.time,
                self._should_keep_farms_producing(),
                self._cultivate_missing_wood(),
                self._would_spend_past_plan_building((0, 60000, 0, 0), ignore_age_defer=True),
                self.resources[1],
                self._age_up_needs_food(),
            )
        )
    return _orig_idle(self)


Computer._idle_resource_buildings_produce = idle

last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 60000:
        continue
    last[0] = t
    print(f"--- t={t//1000}s line={target._line_nb} res={[round(x/1000) for x in target.resources]}")
    print(f"    cultivate_missing_wood={target._cultivate_missing_wood()} "
          f"keep_farms={target._should_keep_farms_producing()} "
          f"defer_farm_expansion={target._should_defer_food_building_expansion((0, 60000, 0, 0))}")
    for u in getattr(target, "units", ()) or ():
        tn = getattr(u, "type_name", "?")
        if tn not in ("farm", "mill", "town_center"):
            continue
        print(f"    {tn}: auto_cult={getattr(u,'auto_cultivate',0)} "
              f"mode={getattr(u,'current_production_mode',None)} "
              f"prod={getattr(u,'is_producing',False)} "
              f"qty={getattr(u,'resource_qty',0)//1000} "
              f"pcost={getattr(u,'production_cost','MISSING')} "
              f"orders={[getattr(o,'keyword',None) for o in getattr(u,'orders',()) or ()]} "
              f"manstop={getattr(u,'_user_manually_stopped',None)}")

print()
print("=== _idle_resource_buildings_produce calls (sampled) ===")
for e in _calls[:: max(1, len(_calls) // 25)]:
    print(f"t={e[0]//1000}s keepFarms={e[1]} cultWood={e[2]} stealWood={e[3]} wood={e[4]//1000} needsFood={e[5]}")
