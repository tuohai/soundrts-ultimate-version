"""AoE2 jl1: time-weighted worker mode histogram + distances."""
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

HIST = {c.faction: collections.Counter() for c in comps}
last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] >= 3000:
        last[0] = t
        for c in comps:
            for u in c._workers:
                go = c._worker_gather_order(u)
                if go is None:
                    kw = "nogather:" + str(
                        getattr(u.orders[0], "keyword", None) if u.orders else "-"
                    )
                else:
                    kw = f"r{c._target_resource_index(getattr(go,'target',None))}:{getattr(go,'mode',None)}"
                HIST[c.faction][kw] += 3.0

for c in comps:
    print(f"=== {c.faction} (3s ticks)")
    tot = sum(HIST[c.faction].values())
    for k, v in sorted(HIST[c.faction].items(), key=lambda kv: -kv[1]):
        print(f"    {v:7.0f}s {v/max(tot,1)*100:5.1f}%  {k}")
    # layout
    origin = None
    for u in c.units:
        if getattr(u, "type_name", None) in ("town_center",):
            origin = u
            break
    if origin is not None:
        for u in c.units:
            tn = getattr(u, "type_name", None)
            if tn in ("farm", "mill", "frank_mill", "town_center"):
                print(f"    {tn}#{getattr(u,'id','?')} d={abs(u.x-origin.x)}/{abs(u.y-origin.y)}")
