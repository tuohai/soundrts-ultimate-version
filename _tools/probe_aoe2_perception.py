"""AoE2 jl3: what does the AI perceive around its town center?"""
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
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 1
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

comps = [
    p
    for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]
target = comps[WHICH]

for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()

tc = next(u for u in target.units if getattr(u, "type_name", "") == "town_center")
tc_sq = tc.place
print("TC square:", tc_sq.x, tc_sq.y, "id", tc_sq.id)
print()
print("--- squares near the TC and their object inventory")
for s in world.squares:
    d = abs(s.x - tc_sq.x) + abs(s.y - tc_sq.y)
    if d > 36000:
        continue
    objs = []
    for o in getattr(s, "objects", ()) or ():
        objs.append(
            f"{getattr(o, 'type_name', '?')}"
            f"[land={getattr(o, 'is_a_building_land', False)}"
            f",pl={getattr(o, 'player', None) is not None}]"
        )
    print(f"  sq=({s.x},{s.y}) id={s.id} terrain={getattr(s,'terrain',None)} obs={s in target.observed_squares} objs={objs}")

print()
print("--- meadow objects in perception/memory near the TC")
near = [
    o for o in (target.perception | target.memory)
    if getattr(o, "is_a_building_land", False)
]
for o in sorted(near, key=lambda o: (abs(o.place.x - tc_sq.x) + abs(o.place.y - tc_sq.y), o.id)):
    p = o.place
    print(f"  meadow id={o.id} sq=({p.x},{p.y}) dist={abs(p.x - tc_sq.x) + abs(p.y - tc_sq.y)} "
          f"perception={o in target.perception} memory={o in target.memory}")

print()
print("--- is_ok_for_warehouse(resource3) per nearby square")
for s in world.squares:
    d = abs(s.x - tc_sq.x) + abs(s.y - tc_sq.y)
    if d > 24000:
        continue
    print(f"  sq=({s.x},{s.y}) ok_for_resource3={target.is_ok_for_warehouse(s, 'resource3')}")
