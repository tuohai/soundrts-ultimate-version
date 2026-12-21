"""AoE2 jl3: exact coordinates of TC / mill / farms / workers."""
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
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 24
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
print(f"map={MAPNAME} seed={SEED} minutes={MINUTES} square_width={world.square_width}")


def xy(u):
    p = getattr(u, "place", None)
    if p is None:
        return None
    return (p.x, p.y)


for c in comps:
    tcs = [u for u in getattr(c, "units", ()) or ()
           if getattr(u, "type_name", "") == "town_center"]
    mills = [u for u in getattr(c, "units", ()) or ()
             if getattr(u, "type_name", "") in ("mill", "frank_mill")]
    farms = [u for u in getattr(c, "units", ()) or ()
             if getattr(u, "type_name", "") == "farm"]
    print(f"\n=== {getattr(c, 'faction', '?')} ===")
    print(f"  TC   {[xy(u) for u in tcs]}")
    print(f"  mill {[xy(u) for u in mills]}")
    print(f"  farm {[xy(u) for u in farms]}")
    bp = c._builders_place()
    print(f"  builders_place {(bp.x, bp.y) if bp is not None else None}")
    print(f"  workers {[(getattr(u,'type_name','?'), xy(u)) for u in getattr(c,'_workers',())]}")


def xy_type(p):
    return (p.x, p.y)
