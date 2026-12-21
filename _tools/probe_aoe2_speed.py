"""AoE2 jl3: measure the real walking speed of a villager (squares per second).

Tracks one villager that has a 'go' order and measures how far it travels
per second, then converts to squares/second using the world square width.
"""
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
    from soundrts.worldplayercomputer import Computer
sys.argv = saved

logging.disable(logging.WARNING)
config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()

MAPNAME = sys.argv[1] if len(sys.argv) > 1 else "jl3.txt"
MINUTES = float(sys.argv[2]) if len(sys.argv) > 2 else 4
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

SW = world.square_width
print(f"square_width={SW}")

prev = {}
samples = []


def vil(u):
    tn = getattr(u, "type_name", "") or ""
    return "villager" in tn or tn in ("peasant", "herdsman")


for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    for c in comps:
        for u in getattr(c, "units", ()) or ():
            if getattr(u, "is_a_building", False) or not vil(u):
                continue
            k = id(u)
            x, y = u.x, u.y
            p = prev.get(k)
            if p is not None:
                dt = t - p[0]
                if dt > 0:
                    dx = abs(x - p[1])
                    dy = abs(y - p[2])
                    if dx + dy > 0:
                        samples.append(((dx + dy) / dt, dx + dy, dt))
            prev[k] = (t, x, y)

if samples:
    speeds = sorted(s[0] for s in samples)
    print(f"moving samples: {len(samples)}")
    print(f"   median speed = {speeds[len(speeds)//2]:.1f} units/s "
          f"= {speeds[len(speeds)//2] / SW:.3f} squares/s")
    print(f"   p90 = {speeds[int(len(speeds)*0.9)]:.1f} units/s "
          f"= {speeds[int(len(speeds)*0.9)] / SW:.3f} squares/s")
    print(f"   max  = {speeds[-1]:.1f} units/s = {speeds[-1] / SW:.3f} squares/s")
    # time to cross one square
    med = speeds[len(speeds) // 2]
    print(f"   time to walk 1 square = {SW / med:.1f}s")
    print(f"   time to walk 24 squares = {24 * SW / med:.1f}s")
    # check the raw speed attribute
    for c in comps:
        for u in getattr(c, "units", ()) or ():
            if vil(u):
                print(f"   {u.type_name}: rules speed={getattr(u, 'speed', None)} "
                      f"actual_speed={getattr(u, '_actual_speed', None)}")
                break
        break
