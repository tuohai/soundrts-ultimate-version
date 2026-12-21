"""AoE2 jl3: distance between drop-off buildings and their resource targets."""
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
    p for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]

for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()

sw = world.square_width
for c in comps:
    print(f"=== player {c.id} {getattr(c,'faction','?')}")
    tc = None
    mill = None
    lumber = None
    farms = []
    for u in getattr(c, "units", ()) or ():
        tn = getattr(u, "type_name", "")
        if tn == "town_center":
            tc = u
        elif tn.endswith("mill") and "lumber" in tn:
            lumber = u
        elif tn.endswith("mill"):
            mill = u
        elif tn == "farm":
            farms.append(u)
    def d(a, b):
        if a is None or b is None:
            return None
        return round(((a.x - b.x) ** 2 + (a.y - b.y) ** 2) ** 0.5 / sw, 2)
    print(f"   tc={d(tc, None)} mill={getattr(mill,'place',None)} lumbermill={getattr(lumber,'place',None)}")
    print(f"   tc-mill dist={d(tc, mill)}  tc-lumber dist={d(tc, lumber)}")
    for f in farms:
        print(f"   farm place={getattr(f.place,'id',None)} "
              f"dist_to_mill={d(f, mill)} dist_to_tc={d(f, tc)} qty={getattr(f,'resource_qty',0)}")
    # wood deposits
    deps = [
        o for o in getattr(c, "perception", None).union(c.memory)
        if getattr(o, "type_name", "") == "wood"
    ]
    for dp in deps[:8]:
        print(f"   wood deposit place={getattr(dp,'place',None)} "
              f"dist_to_lumbermill={d(dp, lumber)} qty={getattr(dp,'qty',0)}")
