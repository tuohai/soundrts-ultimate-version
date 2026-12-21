"""Measure how long a villager takes to walk one map square."""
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
print("square_width", world.square_width)
print("VIRTUAL_TIME_INTERVAL", VIRTUAL_TIME_INTERVAL)

human = DirectClient("idle_human", None)
human.faction = "britons"
human.alliance = "1"
human.interface = type("I", (), {"queue_srv_event": lambda *a, **k: None})()
c = DummyClient("intermediate")
c.faction = "franks"
c.alliance = "2"
world.populate_map([human, c], random_starts=False, equivalents=True)

comp = [p for p in world.players if hasattr(p, "units") and p.faction == "franks"][0]
vil = None
for u in comp.units:
    if getattr(u, "type_name", "") == "frank_villager":
        vil = u
        break
print("vil", vil, "speed", getattr(vil, "speed", None))
print("place", vil.place, vil.x, vil.y)

# measure movement: pick a distant square and time the walk
from soundrts.worldroom import Square

target = None
for sq in world.squares:
    if sq.is_water:
        continue
    d = abs(sq.x - vil.x) + abs(sq.y - vil.y)
    if target is None or d < abs(target.x - vil.x) + abs(target.y - vil.y):
        if d > world.square_width:
            target = sq
print("target square", target.x, target.y, "dist", target.x - vil.x, target.y - vil.y)

vil.take_order(["go", target.id])
start = world.time
last = None
while world.time - start < 60000:
    world.update()
    if vil.place is not target:
        continue
    break
print("walked in", (world.time - start) / 1000.0, "s")
d = abs(target.x - vil.x) + abs(target.y - vil.y)
print("distance units", d, "-> per square:", (world.time - start) / max(1, d / world.square_width))
