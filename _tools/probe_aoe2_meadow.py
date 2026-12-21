"""AoE2 jl3: meadow capacity around the TC — why is the farm 2 squares away?"""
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
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 5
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

for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()

tc = next(
    (u for u in target.units if getattr(u, "type_name", "") in ("town_center", "briton_town_center")),
    None,
)
print("TC:", getattr(tc, "type_name", None), getattr(getattr(tc, "place", None), "x", None), getattr(getattr(tc, "place", None), "y", None))
tc_place = getattr(tc, "place", None)
if tc_place is not None:
    # walk the exit graph from the TC square, listing meadows and buildings
    seen = {tc_place}
    queue = [tc_place]
    qi = 0
    while qi < len(queue) and qi < 40:
        room = queue[qi]
        qi += 1
        for o in getattr(room, "objects", ()) or ():
            tn = getattr(o, "type_name", None)
            if tn is None:
                continue
            if getattr(o, "is_a_building_land", False):
                used = getattr(o, "is_used", None)
                print(f"  meadow sq=({room.x},{room.y}) id={getattr(o,'id',None)}")
        for e in getattr(room, "exits", ()) or ():
            other = getattr(e, "other_side", None)
            nxt = getattr(other, "place", None) if other is not None else None
            if nxt is not None and nxt not in seen:
                seen.add(nxt)
                queue.append(nxt)
    print(" squares reachable:", len(seen))
    for p in sorted(seen, key=lambda p: (abs(p.x - tc_place.x) + abs(p.y - tc_place.y))):
        d = (abs(p.x - tc_place.x) + abs(p.y - tc_place.y)) // world.square_width
        mead = [
            o for o in getattr(p, "objects", ()) or ()
            if getattr(o, "is_a_building_land", False)
        ]
        orch = any(
            getattr(o, "resource_type", None) == "resource3" for o in getattr(p, "objects", ()) or ()
        )
        print(f"   sq=({p.x},{p.y}) dist={d} meadows={len(mead)} orchard={orch}")
