"""AoE2 jl1: per-farmer throughput + dropoff distance."""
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
    from soundrts.definitions import VIRTUAL_TIME_INTERVAL
    from soundrts.lib.resource import res
    from soundrts.world import World
    from soundrts.worldclient import DummyClient
    from soundrts.worldplayercomputer import Computer

sys.argv = saved

logging.disable(logging.WARNING)
config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()

MAP = ROOT / "mods" / "aoe2" / "multi" / (sys.argv[2] if len(sys.argv) > 2 else "jl1.txt")
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 12

world = World([], 42)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * 1000)
world._build_map()

clients = []
for faction, alliance in [("britons", "1"), ("franks", "2")]:
    c = DummyClient("intermediate")
    c.faction = faction
    c.alliance = alliance
    clients.append(c)
world.populate_map(clients, random_starts=False, equivalents=True)

comps = [
    p for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]
target = comps[0]

# count storage ticks per gather order and food delivered
DROPS = collections.Counter()
ORDER_ID = {}
prev_mode = {}


def watch(ai):
    for u in ai._workers:
        go = ai._worker_gather_order(u)
        if go is None:
            continue
        tid = id(go)
        m = getattr(go, "mode", None)
        key = (id(go), getattr(go.target, "id", None))
        prev = prev_mode.get(id(u))
        if prev != (tid, m):
            if prev is not None and prev[1] == "store":
                DROPS[prev[0][1]] += 1
            prev_mode[id(u)] = (tid, m)


last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    watch(target)
    if t - last[0] >= 60000:
        last[0] = t
        # distance from each farm to its dropoff
        dists = []
        for u in target.units:
            if getattr(u, "auto_cultivate", 0):
                wh = target.nearest_warehouse(u.place, "resource3")
                p = getattr(wh, "place", None) if wh else None
                if p is not None:
                    d = u.place.shortest_path_distance_to(p, target, avoid=True)
                else:
                    d = None
                dists.append((u.id, getattr(wh, "type_name", None), d))
        print(f"t={t//1000}s food={target.resources[2]/1000:.0f} wood={target.resources[1]/1000:.0f} "
              f"nw={len(target._workers)} farm_dists={dists}")
