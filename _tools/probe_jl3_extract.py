"""AoE2 jl3: instrument farm extraction + bank food income."""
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
    from soundrts.worldunit import worldcreature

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

stats = {"calls": 0, "total": 0}
orig_extract = worldcreature.Building.extract_resource


def patched(self, qty):
    r = orig_extract(self, qty)
    if getattr(self, "type_name", None) == "farm":
        stats["calls"] += 1
        stats["total"] += r
        if stats["calls"] % 40 == 0:
            print(
                f"    extract#{stats['calls']} req={qty} got={r} "
                f"qty_after={getattr(self,'resource_qty',None)} "
                f"frac={getattr(self,'_resource_qty_frac',None)} place={self.place.id}"
            )
    return r


worldcreature.Building.extract_resource = patched

# instrument bank store
orig_store = type(comp).store


def patched_store(self, resource_type, qty):
    if self is comp and resource_type == "resource3":
        stats["stored"] = stats.get("stored", 0) + qty
    return orig_store(self, resource_type, qty)


type(comp).store = patched_store

last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 30000:
        continue
    last[0] = t
    farms = [u for u in comp.units if getattr(u, "type_name", "") == "farm"]
    print(
        f"t={t//1000:5d}s bank={comp.resources[2]/1000:7.1f} "
        f"stored_total={stats.get('stored',0)/1000:8.1f} "
        f"extract_calls={stats['calls']} extract_total={stats['total']/1000:8.1f} "
        f"farms={[(f.place.id, getattr(f,'resource_qty',0), getattr(f,'is_producing',None)) for f in farms]}"
    )
