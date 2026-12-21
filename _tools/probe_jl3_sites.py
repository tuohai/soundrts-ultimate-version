"""AoE2 jl3: how many building sites (meadows) are near the TC?"""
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

MAP = ROOT / "mods" / "aoe2" / "multi" / "jl3.txt"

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

# find TC place
tc = None
for u in comp.units:
    if getattr(u, "type_name", "") == "town_center":
        tc = u
        break

print("TC place", getattr(tc, "place", None))
sq = getattr(tc, "place", None)
print("square_width", world.square_width)

# scan all perception/memory building-land objects
lands = [
    o for o in comp.perception.union(comp.memory)
    if getattr(o, "is_a_building_land", False)
]
print("perceived building lands:", len(lands))
for o in lands[:40]:
    p = getattr(o, "place", None)
    d = None
    if p is not None and sq is not None:
        d = ((p.x - sq.x) ** 2 + (p.y - sq.y) ** 2) ** 0.5
    print("   land", getattr(o, "id", None), (p.x, p.y) if p else None, "dist", d)
