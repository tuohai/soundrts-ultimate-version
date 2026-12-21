# -*- coding: utf-8 -*-
"""res jl1: map layout + distances from AI base to gold mines/woods."""
import os, sys, logging, warnings
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.argv = [sys.argv[0]]
warnings.simplefilter("ignore")
logging.disable(logging.WARNING)
from soundrts import config
from soundrts.definitions import VIRTUAL_TIME_INTERVAL, rules
from soundrts.lib.resource import res
from soundrts.world import World
from soundrts.worldclient import DirectClient, DummyClient
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JL1 = ROOT / "res" / "multi" / "jl1.txt"
config.mods = ""
res.set_mods("")
res.load_rules_and_ai()

faction = rules.factions[0] if rules.factions else "human_faction"
world = World([], 42)
world._parse_map(JL1.read_text(encoding="utf-8"))
from soundrts.lib.nofloat import PRECISION as P
world.square_width = int(world.square_width * P)
world._build_map()

print("starting squares:", world.starting_squares)
for s in world.squares:
    print("sq", s.id, "x", s.x, "y", s.y)


class _Stub:
    def queue_srv_event(self, *a, **k):
        pass
    def __getattr__(self, name):
        return lambda *a, **k: None


human = DirectClient("idle_human", None)
human.faction = faction
human.alliance = "1"
human.interface = _Stub()
cpu = DummyClient("intermediate")
cpu.faction = faction
cpu.alliance = "2"
world.populate_map([human, cpu], random_starts=False)
pl = list(world.players)
comp = pl[1]
for u in comp.units:
    print("comp unit", u.id, u.type_name, u.place.id if u.place else None)
base = comp.units[0].place
print("AI base square", base.id)
for s in world.squares:
    d = base.shortest_path_distance_to(s)
    print("  dist to", s.id, d / 1000 if d is not None else None)
