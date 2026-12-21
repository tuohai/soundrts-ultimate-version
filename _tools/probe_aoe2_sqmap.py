"""AoE2 jl3: what squares around each TC can host a farm?"""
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
SEED = int(sys.argv[3]) if len(sys.argv) > 3 else 42
MAP = ROOT / "mods" / "aoe2" / "multi" / MAPNAME


class _StubInterface:
    def queue_srv_event(self, *args, **kwargs):
        pass

    def __getattr__(self, name):
        return lambda *a, **k: None


world = World([], SEED)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * 1000)
world._build_map()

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

sw = world.square_width
print("square_width =", sw)
for ci, c in enumerate(comps):
    units = list(getattr(c, "units", ()) or ())
    tcs = [u for u in units if "town_center" in (getattr(u, "type_name", "") or "")]
    tc = tcs[0].place if tcs else None
    print(f"--- AI{ci} {c.faction} tc=({tc.x},{tc.y}) square=({tc.x // sw},{tc.y // sw})")
    for n in (-2, -1, 0, 1, 2):
        row = []
        for m in (-2, -1, 0, 1, 2):
            x = tc.x + m * sw
            y = tc.y + n * sw
            sq = None
            for s in world.squares:
                if s.x == x and s.y == y:
                    sq = s
                    break
            if sq is None:
                row.append("  --  ")
                continue
            objs = [getattr(o, "type_name", "?") for o in getattr(sq, "objects", ()) or ()]
            land = any(
                getattr(o, "is_a_building_land", False) for o in getattr(sq, "objects", ()) or ()
            )
            row.append(
                ("LAND" if land else "    ")
                + (",".join(objs)[:6] if objs else "......")
            )
        print("   " + " | ".join(f"{c2:<12}" for c2 in row))
