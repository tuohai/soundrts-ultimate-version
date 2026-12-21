"""AoE2 jl3: why is the AI not building a mining camp / lumbermill?"""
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

from soundrts.lib.nofloat import PRECISION as P

world = World([], SEED)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * P)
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
    p
    for p in players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]
target = comps[0]
print(f"watching {getattr(target, 'faction', '?')}")

print("storage names per resource:")
for i in range(4):
    names = target._storage_building_type_names(i)
    print(f"  res{i}: {names}  -> chosen {target._storage_type_for_resource(i)}")
print("worker buildable:", sorted(target._worker_buildable_type_names())[:60])

orig_ensure = type(target)._ensure_deposit_supply
calls = []


def ensure(self, ri):
    calls.append((self.world.time, ri))
    return orig_ensure(self, ri)


type(target)._ensure_deposit_supply = ensure

orig_get = type(target).get
gets = []


def get(self, nb, tp):
    tn = tp if isinstance(tp, str) else getattr(tp, "__name__", "?")
    r = orig_get(self, nb, tp)
    if tn not in ("peasant",) and tn not in [g[1] for g in gets[-40:]]:
        gets.append((self.world.time, tn, r, [int(x) for x in self.resources]))
    return r


type(target).get = get

ticks = int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)
for _ in range(ticks):
    world.update()

print("\nensure_deposit_supply calls:", calls[:40])
print("\ngets:")
for g in gets[:60]:
    print("  ", g)

blds = sorted(
    getattr(u, "type_name", "?")
    for u in target.units
    if getattr(u, "is_a_building", False)
)
print("\nbuildings:", blds)
print("workers:", len(target._workers))
print("res:", [int(x) for x in target.resources])
print("line:", target._line_nb, target._plan[target._line_nb] if target._plan else None)
