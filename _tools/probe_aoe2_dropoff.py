"""AoE2 jl3: where do farm workers actually drop off, and how far is it?"""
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

dropoffs = collections.Counter()
farm_dists = {}
sqw = world.square_width

for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    for u in getattr(target, "_workers", ()) or ():
        orders = getattr(u, "orders", None) or ()
        o = orders[0] if orders else None
        if getattr(o, "keyword", None) != "gather":
            continue
        mode = getattr(o, "mode", None)
        if mode != "bring_back":
            continue
        tgt = getattr(o, "target", None)
        wh = getattr(o, "storage", None)
        if wh is None:
            try:
                wh = target.nearest_warehouse(u.place, "resource3")
            except Exception:
                wh = None
        if wh is None:
            dropoffs["NONE"] += 1
            continue
        key = getattr(wh, "type_name", "?")
        dropoffs[key] += 1
        if tgt is not None:
            try:
                d = tgt.place.shortest_path_distance_to(wh.place, target, avoid=True)
            except Exception:
                d = None
            if d is not None:
                farm_dists[(getattr(tgt, "type_name", "?"), key)] = d

print("bring_back dropoffs:", dict(dropoffs))
print("path distances (world units / squares / one-way seconds @800mm/s):")
for (farm, wh), d in sorted(farm_dists.items()):
    print(f"  {farm} -> {wh}: d={d} squares={d / sqw:.2f} "
          f"walk_s={d / 800:.1f} roundtrip_s={2 * d / 800:.1f}")
