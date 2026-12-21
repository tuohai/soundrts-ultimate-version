"""AoE2 jl3: parameter sweep for the dark-age economy.

Monkeypatches the AI's farm count and lumberjack cap and measures the
resulting feudal click time / food income.  Used to pick the numbers that
let the intermediate AI bank 500 food and click feudal by ~10-12 minutes.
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
FARMS = int(sys.argv[4]) if len(sys.argv) > 4 else 0   # 0 = keep default
LUMBER = int(sys.argv[5]) if len(sys.argv) > 5 else 0  # 0 = keep default
MAP = ROOT / "mods" / "aoe2" / "multi" / MAPNAME

if FARMS:
    _orig_farms = Computer._target_resource_building_count

    def _farms(self, resource_index):
        if resource_index == 2:
            return FARMS
        return _orig_farms(self, resource_index)

    Computer._target_resource_building_count = _farms

if LUMBER:
    _orig_cap = Computer._wood_gather_worker_cap

    def _cap(self, n_workers):
        return LUMBER

    Computer._wood_gather_worker_cap = _cap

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
    p for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]

feudal = {}
mil = {}
maxfood = {c.id: 0 for c in comps}
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    for c in comps:
        ups = set(getattr(c, "upgrades", None) or ())
        if "feudal_age" in ups and c.id not in feudal:
            feudal[c.id] = t
        for u in getattr(c, "units", ()) or ():
            tn = getattr(u, "type_name", "?")
            if getattr(u, "is_a_building", False) and (
                tn == "barracks" or tn.endswith("_barracks")
                or tn == "archery_range" or tn.endswith("_archery")
            ):
                mil.setdefault(c.id, t)
                break
        r = getattr(c, "resources", ()) or ()
        if len(r) > 2:
            maxfood[c.id] = max(maxfood[c.id], r[2] // 1000)

print(f"map={MAPNAME} seed={SEED} minutes={MINUTES} farms={FARMS or 'default'} "
      f"lumber={LUMBER or 'default'}")
for c in comps:
    f = feudal.get(c.id)
    m = mil.get(c.id)
    print(f"  {getattr(c, 'faction', '?'):>9} feudal={f // 1000 if f else '-':>6}s "
          f"milbld={m // 1000 if m else '-':>6}s maxfood={maxfood[c.id]:>5} "
          f"final_food={c.resources[2] // 1000:>5} final_wood={c.resources[1] // 1000:>4}")
