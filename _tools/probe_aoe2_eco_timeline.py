"""AoE2 jl3: detailed eco timeline for the intermediate AIs.

Prints, every 60 virtual seconds: resources, worker job breakdown, farm
states, and buildings.  Used to find where the dark-age economy stalls.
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
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 30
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


def _job(u):
    orders = getattr(u, "orders", None) or ()
    if not orders:
        return "idle"
    o = orders[0]
    kw = getattr(o, "keyword", None)
    if kw == "gather":
        t = getattr(o, "target", None)
        rt = getattr(t, "resource_type", None) or getattr(t, "type_name", "?")
        mode = getattr(o, "mode", None)
        return f"g:{rt}/{mode}"
    return str(kw)


def _res_idx(u):
    orders = getattr(u, "orders", None) or ()
    if orders and orders[0].keyword == "gather":
        t = orders[0].target
        return getattr(t, "resource_type", None) or "?"
    return None


def snapshot(c):
    r = [round(x / 1000) for x in getattr(c, "resources", ())]
    ups = set(getattr(c, "upgrades", None) or ())
    jobs = {}
    wood_workers = 0
    for u in getattr(c, "_workers", None) or ():
        j = _job(u)
        jobs[j] = jobs.get(j, 0) + 1
        if _res_idx(u) == "resource2":
            wood_workers += 1
    farms = []
    for u in getattr(c, "units", ()) or ():
        if getattr(u, "type_name", "") == "farm":
            farms.append(
                (
                    round(getattr(u, "resource_qty", 0) / 1000),
                    getattr(u, "current_production_mode", None),
                )
            )
    bld = sorted(
        getattr(u, "type_name", "?")
        for u in getattr(c, "units", ()) or ()
        if getattr(u, "is_a_building", False)
    )
    army = [
        getattr(u, "type_name", "?")
        for u in getattr(c, "units", ()) or ()
        if not getattr(u, "is_a_building", False)
        and getattr(u, "type_name", "") not in ("peasant", "sheep", "wolf")
    ]
    return {
        "res": r,
        "age": "F" if "feudal_age" in ups else "D",
        "line": c._line_nb,
        "jobs": jobs,
        "woodw": wood_workers,
        "farms": farms,
        "bld": bld,
        "army": army,
    }


print(f"map={MAPNAME} seed={SEED} minutes={MINUTES}")
last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 60000:
        continue
    last[0] = t
    print(f"\n=== t={t // 1000}s ===")
    for c in comps:
        s = snapshot(c)
        print(
            f"  {s['res']} age={s['age']} line={s['line']} woodw={s['woodw']} "
            f"farms={s['farms']} army={s['army']}"
        )
        print(f"      jobs={s['jobs']}")
        print(f"      bld={s['bld']}")
