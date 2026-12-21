"""AoE2 jl3: PATH distance from drop-off to each resource target."""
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
    from soundrts.definitions import VIRTUAL_TIME_INTERVAL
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
    p for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]

for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()

sw = world.square_width
SPEED = 800  # units/s


def pdist(c, a, b):
    if a is None or b is None:
        return None
    try:
        d = a.shortest_path_distance_to(b, c, avoid=True)
    except Exception:
        return None
    if d is None or d == float("inf"):
        return None
    return d / sw


for c in comps:
    tc = mill = lumber = None
    farms = []
    for u in getattr(c, "units", ()) or ():
        tn = getattr(u, "type_name", "")
        if tn == "town_center":
            tc = u
        elif "lumber" in tn:
            lumber = u
        elif tn.endswith("mill"):
            mill = u
        elif tn == "farm":
            farms.append(u)
    tcpl = getattr(tc, "place", None)
    mlpl = getattr(mill, "place", None)
    lbpl = getattr(lumber, "place", None)
    print(f"=== player {c.id} {getattr(c,'faction','?')}")
    print(f"   tc={getattr(tcpl,'id',None)} mill={getattr(mlpl,'id',None)} "
          f"lumbermill={getattr(lbpl,'id',None)}")
    print(f"   PATH tc->mill={pdist(c,tcpl,mlpl)} tc->lumber={pdist(c,tcpl,lbpl)}")
    for f in farms:
        fp = getattr(f, "place", None)
        print(f"   farm id{f.id} PATH to mill={pdist(c,fp,mlpl)} to tc={pdist(c,fp,tcpl)} "
              f"qty={getattr(f,'resource_qty',0)}")
    deps = [
        o for o in getattr(c, "perception", None).union(c.memory)
        if getattr(o, "type_name", "") == "wood"
    ]
    seen = set()
    for dp in deps:
        if dp.id in seen:
            continue
        seen.add(dp.id)
        d_lb = pdist(c, getattr(dp, "place", None), lbpl)
        print(f"   wood id{dp.id} qty={getattr(dp,'qty',0)} PATH to lumbermill={d_lb}")
