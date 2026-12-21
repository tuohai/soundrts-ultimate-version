"""AoE2 jl3: per-worker gather mode duty cycle + measured food rate.

For every worker of the watched AI, sample its gather order mode every
tick (mode is None / go_gather / gather / bring_back / store) and count.
This tells us how much of the worker's life is spent actually extracting
versus walking, which is the difference between the rules rate (0.32/s)
and the observed rate.
"""
from __future__ import annotations

import collections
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
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 10
SEED = int(sys.argv[3]) if len(sys.argv) > 3 else 42
WHICH = int(sys.argv[4]) if len(sys.argv) > 4 else 0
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
target = comps[WHICH]
print(f"watching {getattr(target, 'faction', '?')} id={target.id}")

modes = collections.defaultdict(collections.Counter)
farm_harvest = collections.Counter()
prev_qty = {}
start_food = None

for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    for u in getattr(target, "_workers", ()) or ():
        orders = getattr(u, "orders", None) or ()
        o = orders[0] if orders else None
        kw = getattr(o, "keyword", None)
        if kw != "gather":
            modes[u.id]["other:" + str(kw)] += 1
            continue
        mode = getattr(o, "mode", None) or "go_gather"
        modes[u.id][mode] += 1
    for u in getattr(target, "units", ()) or ():
        if getattr(u, "type_name", "") != "farm":
            continue
        q = getattr(u, "resource_qty", 0) or 0
        p = prev_qty.get(u.id)
        if p is not None and q < p:
            farm_harvest[u.id] += p - q
        prev_qty[u.id] = q

r = target.resources
print(f"food={r[2] / 1000:.0f} wood={r[1] / 1000:.0f}")
tot = collections.Counter()
for wid, cnt in modes.items():
    tot.update(cnt)
print("total mode ticks:", dict(tot))
for wid, cnt in modes.items():
    print(f"  worker {wid}: {dict(cnt)}")
print("farm harvest per farm:", dict(farm_harvest))
print(f"total farm harvest: {sum(farm_harvest.values())} food over {MINUTES} min")
