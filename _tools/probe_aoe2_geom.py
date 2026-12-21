"""AoE2 jl3: where are the mill / farm / TC, and how long is the food round trip?"""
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
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 20
SEED = int(sys.argv[3]) if len(sys.argv) > 3 else 42
WHICH = int(sys.argv[4]) if len(sys.argv) > 4 else 1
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
players = list(world.players)
comps = [
    p for p in players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]
target = comps[WHICH]
print(f"watching {getattr(target, 'faction', '?')}")
print("square_width(internal per tile) =", world.square_width)

for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t < 200000:
        continue
    if t > 210000:
        break
    print(f"--- t={t//1000}s")
    for u in target.units:
        if not getattr(u, "is_a_building", False):
            continue
        p = getattr(u, "place", None)
        print(
            f"  {getattr(u, 'type_name', '?'):<16} place=({getattr(p,'x',None)},{getattr(p,'y',None)}) "
            f"id={getattr(p,'id',None)} qty={getattr(u,'resource_qty',0)//1000} "
            f"mode={getattr(u,'current_production_mode',None)!r}"
        )
    for d in sorted(target.memory, key=lambda o: getattr(o, "id", 0)):
        tn = getattr(d, "type_name", None)
        if tn not in ("orchard", "wood"):
            continue
        p = getattr(d, "place", None)
        print(f"  deposit {tn:<10} place=({getattr(p,'x',None)},{getattr(p,'y',None)}) id={getattr(p,'id',None)}")

    # round trip estimate
    mill = next((u for u in target.units if getattr(u, "type_name", "") == "mill"), None)
    farm = next((u for u in target.units if getattr(u, "type_name", "") == "farm"), None)
    if mill is not None and farm is not None:
        mp = mill.place
        fp = farm.place
        dx = abs(mp.x - fp.x)
        dy = abs(mp.y - fp.y)
        tiles = (dx + dy) / world.square_width
        speed = 800  # internal units / second
        walk_one_way = (dx + dy) / speed
        extract = 10 / 0.32
        print(
            f"  mill=({mp.x},{mp.y}) farm=({fp.x},{fp.y}) dx={dx} dy={dy} "
            f"tiles={tiles:.2f} walk_1way={walk_one_way:.1f}s extract={extract:.1f}s "
            f"cycle={2*walk_one_way+extract:.1f}s -> rate={10/(2*walk_one_way+extract):.3f} food/s/worker"
        )
