"""AoE2 jl3: why is farm harvesting so slow?

Measures, per worker: gather_rate lookup, time in gather mode, actual food
extracted, and how often the near-enough test fails.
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
    from soundrts.worldorders.gathering import GatherOrder

    sys.argv = saved

logging.disable(logging.WARNING)
config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()

MAP = ROOT / "mods" / "aoe2" / "multi" / "jl3.txt"
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 6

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
for faction, alliance in [("franks", "2")]:
    c = DummyClient("intermediate")
    c.faction = faction
    c.alliance = alliance
    clients.append(c)
world.populate_map(clients, random_starts=False, equivalents=True)

comp = [
    p
    for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
][0]

w = comp._workers[0] if comp._workers else None
print("worker class:", type(w).__name__ if w else None)
if w is not None:
    print("gather_rate attr:", getattr(w, "gather_rate", None))
    print("has gather_rate_farm:", hasattr(w, "gather_rate_farm"))

stats = collections.Counter()
ticks = collections.Counter()
_orig_tick = GatherOrder._continuous_gather_tick


def tick(self):
    tgt = self.target
    if tgt is not None and getattr(tgt, "type_name", None) == "farm":
        stats["farm_ticks"] += 1
        if not self._gather_near_enough():
            stats["near_fail"] += 1
        if getattr(self, "_cont_last_t", None) is None:
            stats["first_tick"] += 1
        r = self.unit.get_gather_rate(self.target.resource_type, self.target)
        stats["rate_sum"] += r
    return _orig_tick(self)


GatherOrder._continuous_gather_tick = tick

_orig_extract = None
from soundrts.worldunit import worldcreature

_orig_extract = worldcreature.Building.extract_resource
ext = collections.Counter()


def patched_extract(self, qty):
    r = _orig_extract(self, qty)
    if getattr(self, "type_name", None) == "farm":
        ext["qty"] += qty
        ext["got"] += r
    return r


worldcreature.Building.extract_resource = patched_extract

last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 60000:
        continue
    last[0] = t
    farms = [u for u in comp.units if getattr(u, "type_name", "") == "farm"]
    print(
        f"t={t//1000:5d}s food_bank={comp.resources[2]/1000:7.1f} "
        f"farms={[(f.place.id, getattr(f,'resource_qty',0)) for f in farms]} "
        f"farm_ticks={stats['farm_ticks']} near_fail={stats['near_fail']} "
        f"first_tick={stats['first_tick']} avg_rate={stats['rate_sum']/max(1,stats['farm_ticks']):.3f} "
        f"ext_req={ext['qty']/1000:.1f} ext_got={ext['got']/1000:.1f}"
    )
    stats.clear()
    ext.clear()
