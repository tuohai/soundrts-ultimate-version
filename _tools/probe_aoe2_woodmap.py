"""AoE2 jl3: wood deposits near each AI and their distance to the drop-off."""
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

for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()

for c in comps:
    woods = [
        o for o in c.perception.union(c.memory)
        if getattr(o, "resource_type", None) == "resource2"
    ]
    base = None
    for u in c.units:
        if getattr(u, "type_name", "") == "town_center":
            base = u.place
            break
    print(f"\n{getattr(c, 'faction', '?')} base={getattr(base, 'name', '?')} "
          f"known_wood={len(woods)}")
    for w in woods[:8]:
        q = getattr(w, "qty", 0)
        d = None
        if base is not None:
            try:
                d = base.shortest_path_distance_to(w.place, c, avoid=True)
            except Exception:
                d = None
        rate = 10 / (2 * (d or 0) / 800.0 + 10 / 0.39)
        print(f"   wood {getattr(w, 'type_name', '?')} qty={q/1000:.0f} "
              f"d={d} sq={(d or 0)/world.square_width:.2f} "
              f"-> {rate*60:.1f} wood/min/lumberjack")
