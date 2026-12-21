"""AoE2 jl3: farm placement + gather efficiency audit.

For each AI: mill/TC positions, farm positions, distance from the mill,
and the measured food delivered per worker-minute (efficiency).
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
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 24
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
    p for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]
print(f"map={MAPNAME} seed={SEED} minutes={MINUTES}")


def pos_of(u):
    p = getattr(u, "place", None)
    if p is None:
        return None
    try:
        return (p.x, p.y)
    except Exception:
        return None


def dist(a, b):
    if a is None or b is None:
        return -1
    return int(((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5)


last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 180000:
        continue
    last[0] = t
    for c in comps:
        r = getattr(c, "resources", ()) or ()
        food = r[2] if len(r) > 2 else 0
        wood = r[1] if len(r) > 1 else 0
        mills = [u for u in getattr(c, "units", ()) or ()
                 if getattr(u, "type_name", "") in ("mill", "frank_mill")]
        tcs = [u for u in getattr(c, "units", ()) or ()
               if getattr(u, "type_name", "") == "town_center"]
        farms = [u for u in getattr(c, "units", ()) or ()
                 if getattr(u, "type_name", "") == "farm"]
        millp = pos_of(mills[0]) if mills else None
        tcp = pos_of(tcs[0]) if tcs else None
        fpos = [(pos_of(f), getattr(f, "resource_qty", 0) // 1000) for f in farms]
        d_mill = [dist(f[0], millp) for f in fpos]
        d_tc = [dist(f[0], tcp) for f in fpos]
        print(f"t={t // 1000:5d} {getattr(c, 'faction', '?'):>8} food={food // 1000:4d} "
              f"wood={wood // 1000:4d} vils={c.nb('peasant')} "
              f"farms={len(farms)} d(mill)={d_mill} d(tc)={d_tc} "
              f"qty={[f[1] for f in fpos]}")
