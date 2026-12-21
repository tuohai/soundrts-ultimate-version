"""jl3: gold + military production + army state per AI.

Usage: python _tools/probe_jl3_military.py [minutes]
"""
from __future__ import annotations

import os
import sys
import warnings
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

saved = sys.argv
sys.argv = [saved[0] if saved else "probe"]
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    from soundrts import config
    from soundrts.definitions import VIRTUAL_TIME_INTERVAL, rules
    from soundrts.lib.nofloat import PRECISION as P
    from soundrts.lib.resource import res
    from soundrts.world import World
    from soundrts.worldclient import DummyClient
    from soundrts.worldplayercomputer import Computer
    from soundrts.worldunit import Soldier
sys.argv = saved

config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()

MAP = ROOT / "mods" / "aoe2" / "multi" / "jl3.txt"
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 20

world = World([], 42)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * P)
world._build_map()

clients = []
for i, fac in enumerate(["britons", "franks", "chinese", "mongols"], start=1):
    c = DummyClient("intermediate")
    c.faction = fac
    c.alliance = str(i)
    clients.append(c)
world.populate_map(clients, random_starts=False, equivalents=True)

comps = [
    p
    for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]


def worker_split(c):
    d = {}
    for u in list(getattr(c, "_workers", []) or []):
        o = (getattr(u, "orders", None) or ())
        if not o:
            k = "idle"
        else:
            t = getattr(o[0], "target", None)
            k = getattr(t, "type_name", None) or getattr(o[0], "keyword", "?")
        d[k] = d.get(k, 0) + 1
    return d


def build_names(c):
    out = []
    for u in c.units:
        if getattr(u, "is_a_building", False):
            out.append(getattr(u, "type_name", "?"))
        else:
            t = getattr(u, "type", None)
            tn = getattr(t, "__name__", None) or getattr(t, "type_name", None)
            if tn and not getattr(u, "is_a_building", False):
                out.append(tn)
    return out


last = -1
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    minute = int(world.time / 60000)
    if minute == last:
        continue
    last = minute
    if minute % 4:
        continue
    for c in comps:
        army = [u.type_name for u in c.units if isinstance(u, Soldier)]
        print(
            f"t={minute:3d}m {c.faction:9s} gold={c.resources[0]//P:4d} "
            f"food={c.resources[2]//P:4d} wood={c.resources[1]//P:4d} "
            f"upgrades={list(getattr(c,'upgrades',()) or ())} "
            f"army={army} "
            f"split={worker_split(c)}"
        )
