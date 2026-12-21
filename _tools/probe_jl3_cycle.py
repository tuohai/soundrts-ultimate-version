# -*- coding: utf-8 -*-
"""jl3: the lumberjack cycle, measured in seconds.

For one lumberjack: how long to walk to the wood, how long to chop 10 wood,
how long to walk back, and what the resulting wood/minute is.  Compare with
AoE2 DE: 0.39 wood/s gather rate, carry 10 -> 25.6 s of chopping, and the
walk should be a few seconds, not tens.
"""
from __future__ import annotations

import logging
import os
import sys
import warnings
from collections import Counter
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

logging.getLogger().setLevel(logging.CRITICAL)
for _n in ("warning", "info", "debug", "error"):
    setattr(logging, _n, lambda *a, **k: None)

saved = sys.argv
sys.argv = [sys.argv[0]]
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    from soundrts import config

    config.debug_mode = 0
    config.mods = "aoe2"
    from soundrts.lib.resource import res

    res.set_mods("aoe2")
    res.load_rules_and_ai()
    from soundrts.lib.nofloat import PRECISION
    from soundrts.world import World
    from soundrts.worldclient import DirectClient, DummyClient
    from soundrts.worldplayercomputer import Computer

sys.argv = saved

MAP = ROOT / "mods" / "aoe2" / "multi" / "jl3.txt"


class _StubInterface:
    def queue_srv_event(self, *a, **k):
        pass

    def __getattr__(self, n):
        return lambda *a, **k: None


world = World([], 42)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * PRECISION)
world._build_map()
human = DirectClient("idle_human", None)
human.faction = "britons"
human.alliance = "1"
human.interface = _StubInterface()
clients = [human]
for i, fac in enumerate(["franks", "chinese", "mongols"]):
    c = DummyClient("intermediate")
    c.faction = fac
    c.alliance = str(i + 2)
    clients.append(c)
world.populate_map(clients, random_starts=False, equivalents=True)

comps = [
    p
    for p in world.players
    if isinstance(p, Computer) and getattr(p.client, "AI_type", None) == "intermediate"
]
FR = [c for c in comps if c.faction == "franks"][0]

# Path distance from the wood deposit to the town center.
tc = None
for u in FR.units:
    if getattr(u, "type_name", None) == "town_center":
        tc = u
        break

print("=== villager speed ===")
_v = None
for u in FR.units:
    if getattr(u, "is_a_worker", False) or "villager" in (getattr(u, "type_name", "") or ""):
        _v = u
        break
if _v is not None:
    print(
        f"  type={getattr(_v, 'type_name', None)} speed={getattr(_v, 'speed', None)} "
        f"actual={getattr(_v, 'actual_speed', None)}"
    )

print("\n=== wood deposits: path distance to town center ===")
for o in FR.perception.union(FR.memory):
    if getattr(o, "resource_type", None) != "resource2":
        continue
    if getattr(o, "qty", 0) <= 0:
        continue
    p = o.place
    euclid = ((p.x - tc.x) ** 2 + (p.y - tc.y) ** 2) ** 0.5
    try:
        pathd = p.shortest_path_distance_to(tc.place, FR, avoid=True)
    except Exception as e:
        pathd = f"ERR {e}"
    print(
        f"  sq={p.id:3d} qty={getattr(o,'qty',0)//1000:5d} "
        f"euclid={euclid/SW if (SW:=world.square_width) else 0:.2f}sq "
        f"path={pathd}"
    )

# Measure the real cycle of one lumberjack.
print("\n=== lumberjack cycle (one worker, 3 minutes) ===")
modes = Counter()
mode_t = Counter()
last_t = world.time
last_mode = {}
while world.time < 8 * 60 * 1000:
    world.update()
    now = world.time
    dt = (now - last_t) / 1000.0
    for u in getattr(FR, "_workers", ()) or ():
        orders = getattr(u, "orders", None) or ()
        o = orders[0] if orders else None
        if getattr(o, "keyword", None) != "gather":
            continue
        tgt = getattr(o, "target", None)
        if getattr(tgt, "resource_type", None) != "resource2":
            continue
        m = getattr(o, "mode", None) or "?"
        modes[m] += 1
        prev = last_mode.get(id(u))
        if prev and prev != m:
            mode_t[prev] += 1  # one "transition" per mode change
        last_mode[id(u)] = m
    last_t = now
    if world.time > 6 * 60 * 1000:
        break

total = sum(modes.values())
print(f"  tick share: " + ", ".join(f"{m}={100.0*c/total:.1f}%" for m, c in modes.most_common()))
