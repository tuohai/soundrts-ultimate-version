# -*- coding: utf-8 -*-
"""jl3: instrument the continuous gather tick (why is wood so slow?)."""
from pathlib import Path
import os
import sys

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from soundrts import config

config.mods = "aoe2"

from soundrts.lib.resource import res

res.set_mods("aoe2")
res.load_rules_and_ai()

from soundrts.definitions import VIRTUAL_TIME_INTERVAL
from soundrts.lib.nofloat import PRECISION
from soundrts.world import World
from soundrts.worldclient import DummyClient
from soundrts.worldplayercomputer import Computer
from soundrts.worldorders import gathering as gathering_mod

MAP = ROOT / "mods" / "aoe2" / "multi" / "jl3.txt"

world = World([], 42)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * PRECISION)
world._build_map()

clients = []
for i, (fac, ai) in enumerate(
    [("britons", "intermediate"), ("franks", "intermediate"), ("mongols", "intermediate")],
    start=1,
):
    c = DummyClient(ai)
    c.faction = fac
    c.alliance = str(i)
    clients.append(c)
world.populate_map(clients, random_starts=False, equivalents=True)

comps = [
    p
    for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]

STATS = {}
_orig = gathering_mod.GatherOrder._continuous_gather_tick


def _tick(self):
    before = self._cargo_amount()
    _orig(self)
    after = self._cargo_amount()
    t = getattr(self.target, "type_name", None)
    key = (self.unit.player.faction, t)
    s = STATS.setdefault(key, {"ticks": 0, "gain": 0, "dt": 0.0, "near": 0})
    s["ticks"] += 1
    s["gain"] += after - before
    if self.mode == "gather":
        s["near"] += 1
    last = getattr(self, "_cont_last_t", None)
    if last is not None:
        s["dt"] = max(s["dt"], (world.time - last) / 1000.0)


gathering_mod.GatherOrder._continuous_gather_tick = _tick

LIMIT = int(sys.argv[1]) * 60 * 1000 if len(sys.argv) > 1 else 20 * 60 * 1000
ticks = int(LIMIT / VIRTUAL_TIME_INTERVAL)
for i in range(ticks):
    world.update()

print(f"game seconds = {world.time/1000:.0f}")
for (fac, dep), s in sorted(STATS.items(), key=lambda kv: str(kv[0])):
    print(
        f"{fac:9s} {str(dep):14s} ticks={s['ticks']:6d} in_gather_mode={s['near']:6d} "
        f"gain={s['gain']//PRECISION:6d}  max_dt={s['dt']:.2f}s"
    )
