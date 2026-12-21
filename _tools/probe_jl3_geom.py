"""AoE2 jl3: map geometry — start square, TC, wood, farms."""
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
    from soundrts.worldresource import Deposit

    sys.argv = saved

logging.disable(logging.WARNING)
config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()

MAP = ROOT / "mods" / "aoe2" / "multi" / "jl3.txt"
MINUTES = 1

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

tc = [u for u in comp.units if "town_center" in getattr(u, "type_name", "")]
print("TC:", [(u.type_name, u.place.id, u.place.x, u.place.y) for u in tc])
print("starting place:", getattr(comp, "starting_place", None))
print("squares:", world.nb_columns, world.nb_lines, "width", world.square_width)

wood = [
    d for d in world.get_deposits(1)
    if getattr(d, "resource_type", None) == "resource2"
]
print("wood deposits:")
for d in wood:
    p = d.place
    dist = None
    if tc and p:
        dist = tc[0].place.shortest_path_distance_to(p, comp, avoid=True)
    print(f"   {p.id if p else None} qty={getattr(d,'qty',None)} dist_from_tc={dist}")

gold = [
    d for d in world.get_deposits(1)
    if getattr(d, "resource_type", None) == "resource1"
]
print("gold deposits:")
for d in gold:
    p = d.place
    dist = None
    if tc and p:
        dist = tc[0].place.shortest_path_distance_to(p, comp, avoid=True)
    print(f"   {p.id if p else None} qty={getattr(d,'qty',None)} dist_from_tc={dist}")
