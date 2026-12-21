"""AoE2 jl3: why is the farm meadow 2 tiles from the mill?"""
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
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 3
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

import soundrts.worldplayercomputer_sc_build as scb

_orig_choose = scb.choose_build_target


def choose(ai, building_type, starting_place=None, resource_type=None):
    tn = getattr(building_type, "type_name", str(building_type))
    if ai is target and tn == "farm":
        print(f"[{world.time//1000}s] choose farm start=({getattr(starting_place,'x',None)},"
              f"{getattr(starting_place,'y',None)})")
        seen = {starting_place}
        queue = [starting_place]
        qi = 0
        depth = {starting_place: 0}
        while qi < len(queue) and qi < 40:
            room = queue[qi]
            qi += 1
            for o in getattr(room, "objects", ()) or ():
                if not scb._is_building_land_obj(o):
                    continue
                if o not in ai.perception and o not in ai.memory:
                    print(f"      sq=({room.x},{room.y}) meadow NOT SEEN")
                    continue
                danger = ai.square_is_dangerous(room)
                print(f"      sq=({room.x},{room.y}) meadow SEEN dangerous={danger} "
                      f"obj=({o.x},{o.y})")
            for e in getattr(room, "exits", ()) or ():
                other = getattr(e, "other_side", None)
                nxt = getattr(other, "place", None) if other is not None else None
                if nxt is None or nxt in seen:
                    continue
                seen.add(nxt)
                depth[nxt] = depth[room] + 1
                queue.append(nxt)
        print("      squares reached:", sorted(
            ((getattr(s, 'x', None), getattr(s, 'y', None), depth[s]) for s in seen),
            key=lambda x: x[2]))
    return _orig_choose(ai, building_type, starting_place, resource_type)


scb.choose_build_target = choose
import soundrts.worldplayercomputer as wpc
wpc.choose_build_target = choose

for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
