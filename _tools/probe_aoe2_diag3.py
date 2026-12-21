# -*- coding: utf-8 -*-
"""AoE2 jl3: full economy/decision diagnostic for one intermediate AI."""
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
    from soundrts.worldclient import DummyClient
    from soundrts.worldplayercomputer import Computer
sys.argv = saved

logging.disable(logging.WARNING)
config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()

MAPNAME = sys.argv[1] if len(sys.argv) > 1 else "jl3.txt"
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 14
SEED = int(sys.argv[3]) if len(sys.argv) > 3 else 42
WHICH = int(sys.argv[4]) if len(sys.argv) > 4 else 0
MAP = ROOT / "mods" / "aoe2" / "multi" / MAPNAME

world = World([], SEED)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * 1000)
world._build_map()

p1 = DummyClient("intermediate")
p1.faction = "britons"
p1.alliance = "1"
p2 = DummyClient("intermediate")
p2.faction = "franks"
p2.alliance = "2"
world.populate_map([p1, p2], random_starts=False, equivalents=True)

comps = [
    x for x in world.players
    if isinstance(x, Computer) and getattr(x, "AI_type", None) == "intermediate"
]
c = comps[WHICH]
print("faction:", getattr(c, "faction", "?"))

prev = None
last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 30000:
        continue
    last[0] = t
    res = list(getattr(c, "resources", []) or [])
    d = ""
    if prev is not None:
        dt = (t - prev[0]) / 1000.0
        d = " dW=%+.1f dF=%+.1f" % (
            (res[1] - prev[1][1]) / dt,
            (res[2] - prev[1][2]) / dt,
        )
    prev = (t, res)

    vil = [u for u in c.units if getattr(u, "type_name", "") in
           ("peasant", "frank_villager")]
    nw = nf = 0
    for w in vil:
        o = getattr(w, "order", None) or (getattr(w, "orders", None) or [None])[0]
        kw = getattr(o, "keyword", None)
        tgt = getattr(o, "target", None)
        rtype = getattr(tgt, "resource_type", None)
        if rtype == "resource2" or (kw == "gather" and getattr(tgt, "type_name", "") == "wood"):
            nw += 1
        elif rtype == "resource3" or getattr(tgt, "type_name", "") in ("farm", "orchard"):
            nf += 1
    farms = [u for u in c.units if getattr(u, "type_name", "") == "farm"]
    mills = [u for u in c.units if "mill" in (getattr(u, "type_name", "") or "")]
    lums = [u for u in c.units if "lumber" in (getattr(u, "type_name", "") or "")]
    home = getattr(c, "_builders_place", lambda: None)()
    print(f"t={t//1000}s res(g,w,f)={[round(x/1000) for x in res[:3]]}{d} "
          f"vil={len(vil)} onWood={nw} onFood={nf} farms={len(farms)} "
          f"mill={[ (getattr(m.place,'x',0),getattr(m.place,'y',0)) for m in mills]} "
          f"lum={[ (getattr(l.place,'x',0),getattr(l.place,'y',0)) for l in lums]} "
          f"home=({getattr(home,'x',0)},{getattr(home,'y',0)})")
    # decisions
    try:
        print("     caps: woodcap=%s foodoutranks=%s saving=%s hold_vil=%s "
              "plan_reserve=%s farmwoodneed=%s cultivate=%s" % (
                  c._wood_gather_worker_cap(len(vil)),
                  c._dark_age_food_outranks_wood(),
                  c._saving_food_for_age(),
                  c._should_hold_extra_workers(len(vil), "peasant"),
                  c._plan_expensive_wood_reserve(ignore_age_defer=True) // 1000,
                  c._farm_engine_wood_need() // 1000,
                  c._cultivate_missing_wood() // 1000,
              ))
    except Exception as e:
        print("     decision error:", e)
    # farm distances to food dropoff
    fd = c._food_dropoff_place()
    for f in farms:
        p = getattr(f, "place", None)
        dist = None
        if fd is not None and p is not None:
            try:
                dist = round(fd.shortest_path_distance_to(p, c, avoid=True))
            except Exception:
                dist = "?"
        print("       farm@(%s,%s) qty=%s mode=%r dist_to_dropoff=%s" % (
            getattr(p, "x", None), getattr(p, "y", None),
            getattr(f, "resource_qty", None),
            getattr(f, "current_production_mode", None),
            dist,
        ))
