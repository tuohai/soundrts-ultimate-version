"""AoE2 jl3: farm placement anchor + food-rate model.

Prints, for each AI, where its farms sit relative to the food drop-off
(mill / town center) and the resulting farmer duty cycle.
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
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 12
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
print(f"map={MAPNAME} seed={SEED}")

sqw = world.square_width
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()

for c in comps:
    farms = []
    dropoffs = []
    for u in c.units:
        if not getattr(u, "is_a_building", False):
            continue
        tn = getattr(u, "type_name", "?")
        if getattr(u, "auto_cultivate", 0) and getattr(u, "production_type", None) == "resource3":
            farms.append(u)
        if "resource3" in (getattr(u, "storable_resource_types", ()) or ()):
            dropoffs.append(u)
    print(f"\n{getattr(c, 'faction', '?')}: farms={len(farms)} "
          f"dropoffs={[getattr(d, 'type_name', '?') for d in dropoffs]} "
          f"workers={len(getattr(c, '_workers', ()) or ())}")
    for f in farms:
        best = None
        for d in dropoffs:
            try:
                dist = f.place.shortest_path_distance_to(d.place, c, avoid=True)
            except Exception:
                dist = None
            if dist is not None and (best is None or dist < best[0]):
                best = (dist, getattr(d, "type_name", "?"))
        if best is None:
            print(f"    farm at {f.place.name}: no drop-off")
            continue
        dist = best[0]
        walk_s = dist / 800.0
        cycle = 2 * walk_s + 10 / 0.32
        rate = 10 / (cycle / 60.0)
        print(f"    farm at {f.place.name}: -> {best[1]} d={dist} "
              f"({dist / sqw:.2f} sq) walk={walk_s:.0f}s "
              f"cycle={cycle:.0f}s rate={rate:.1f} food/min/farmer")
