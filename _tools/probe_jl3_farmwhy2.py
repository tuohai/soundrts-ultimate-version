# -*- coding: utf-8 -*-
"""jl3: why do farms stay full while workers are ordered to gather from them?

Hooks the *instance* class of the farm so the original method is not
re-entered, and reports the GatherOrder mode of the workers targeting a farm.
"""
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

MAP = ROOT / "mods" / "aoe2" / "multi" / "jl3.txt"

world = World([], 42)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * PRECISION)
world._build_map()

clients = []
for i, (fac, ai) in enumerate(
    [("britons", "intermediate"), ("franks", "intermediate"), ("chinese", "intermediate"), ("mongols", "intermediate")],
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

stats = {}
_orig = {}


def _install(cls):
    if cls in _orig:
        return
    orig = cls.extract_resource

    def hook(self, qty, _orig=orig):
        out = _orig(self, qty)
        if out and getattr(self, "type_name", "") in ("farm", "pasture"):
            s = stats.setdefault(id(self.player), {"out": 0, "calls": 0, "zero": 0})
            s["out"] += out
            s["calls"] += 1
            if not out:
                s["zero"] += 1
        return out

    cls.extract_resource = hook
    _orig[cls] = orig


def _install_all():
    from soundrts.worldunit import worldcreature

    _install(worldcreature.Building)


_install_all()

LIMIT = int(sys.argv[1]) * 60 * 1000 if len(sys.argv) > 1 else 12 * 60 * 1000
ticks = int(LIMIT / VIRTUAL_TIME_INTERVAL)
next_log = 0
prev_out = {}

for i in range(ticks):
    world.update()
    t = world.time
    if t >= next_log:
        next_log += 60 * 1000
        for c in comps:
            key = id(c)
            s = stats.get(key, {"out": 0, "calls": 0, "zero": 0})
            po = prev_out.get(key, 0)
            prev_out[key] = s["out"]
            farms = [u for u in c.units if getattr(u, "type_name", "") == "farm"
                     and getattr(u, "is_a_building", False)]
            stock = sum(getattr(u, "resource_qty", 0) for u in farms)
            # workers ordered to gather from a farm: report their order mode
            modes = {}
            for w in c._workers:
                for o in (getattr(w, "orders", None) or ()):
                    if getattr(o, "keyword", "") != "gather":
                        continue
                    tgt = getattr(o, "target", None)
                    if getattr(tgt, "type_name", "") != "farm":
                        continue
                    m = getattr(o, "mode", None)
                    modes[m] = modes.get(m, 0) + 1
                    # where is the worker vs the farm?
            # distance worker -> farm
            wd = []
            for w in c._workers:
                for o in (getattr(w, "orders", None) or ()):
                    if getattr(o, "keyword", "") != "gather":
                        continue
                    tgt = getattr(o, "target", None)
                    if getattr(tgt, "type_name", "") != "farm":
                        continue
                    if w.place is None or tgt.place is None:
                        continue
                    wd.append(
                        abs(w.place.x - tgt.place.x) + abs(w.place.y - tgt.place.y)
                    )
            print(
                f"t={t/1000:5.0f}s {c.faction:9s} farmstock={stock:4d} farms={len(farms)} "
                f"extracted_delta={(s['out']-po)//PRECISION:+5d} calls={s['calls']:3d} zero={s['zero']:3d} "
                f"farmgather_modes={modes} cheb_dist={wd}"
            )
        print()
