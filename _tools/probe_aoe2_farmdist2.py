"""AoE2 jl3: farm / mill / TC placement and the walk cost they imply."""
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
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 12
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

sqw = world.square_width
speed = rules.unit_class("peasant").speed
print(f"square_width={sqw} peasant speed={speed} -> {sqw / speed:.1f} s per square")
carry = 10
rate = 0.32
gather_s = carry / rate
print(f"gather {carry} food = {gather_s:.1f}s")

last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 30000:
        continue
    last[0] = t
    for c in comps:
        tc = None
        mill = None
        farms = []
        for u in c.units:
            tn = getattr(u, "type_name", "?")
            if tn in ("town_center", "frank_town_center", "briton_town_center"):
                tc = u
            elif tn in ("mill", "frank_mill", "briton_mill"):
                mill = u
            elif tn == "farm":
                farms.append(u)
        if not farms:
            continue
        drop = mill or tc
        rows = []
        for f in farms:
            if drop is None:
                continue
            d = f.place.shortest_path_distance_to(drop.place, c, avoid=True)
            if d is float("inf"):
                d = -1
            walk_s = d * sqw / speed if d and d > 0 else 0
            duty = gather_s / (gather_s + 2 * walk_s) if walk_s else 1.0
            rows.append(
                f"{f.place.name}({getattr(f,'resource_qty',0)}):d={d:.2f}"
                f",walk={walk_s:.0f}s,duty={duty * 100:.0f}%"
            )
        print(f"t={t // 1000:5d} {getattr(c, 'faction', '?'):>8} "
              f"TC={tc.place.name if tc else '-'} mill={mill.place.name if mill else '-'} "
              f"| {' '.join(rows)}")
