"""AoE2 jl1: measure real walk speed and gather-cycle timing for one farmer."""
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
    from soundrts.worldclient import DummyClient
    from soundrts.worldplayercomputer import Computer

sys.argv = saved

logging.disable(logging.WARNING)
config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()

MAP = ROOT / "mods" / "aoe2" / "multi" / "jl1.txt"

world = World([], 42)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * 1000)
world._build_map()

clients = []
for faction, alliance in [("britons", "1"), ("franks", "2")]:
    c = DummyClient("intermediate")
    c.faction = faction
    c.alliance = alliance
    clients.append(c)
world.populate_map(clients, random_starts=False, equivalents=True)

comps = [
    p for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]

for _ in range(400):
    world.update()

c = comps[0]
print("square_width", world.square_width, "VTI", VIRTUAL_TIME_INTERVAL)
w = c._workers[0]
print("worker speed attr", getattr(w, "speed", None),
      "actual", getattr(w, "actual_speed", None),
      "radius", getattr(w, "radius", None))
print("place", w.place.name, w.x, w.y)

# Track position over time for one worker for 60s
prev = (w.x, w.y)
last_t = world.time
for _ in range(int(60000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    if (w.x, w.y) != prev:
        dx = w.x - prev[0]
        dy = w.y - prev[1]
        dist = (dx * dx + dy * dy) ** 0.5
        dt = world.time - last_t
        print(f"t={world.time} moved dist={dist:.0f} dt={dt}ms -> "
              f"{dist*1000.0/max(dt,1):.0f} units/s  place={w.place.name}")
        prev = (w.x, w.y)
        last_t = world.time
