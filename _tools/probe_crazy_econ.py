"""crazyMod z5: trace the ROBOT AI's economy.

Prints, every 30 s:
  * gold / wood / food
  * worker count and how many are on each resource
  * the AI's ``get`` plan line and which token it is stuck on
  * how many laser towers / combat units the AI has
  * the gold income rate over the last window

Used to see why the robot ends the match with 35 laser towers and no army.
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
    from soundrts.definitions import VIRTUAL_TIME_INTERVAL
    from soundrts.lib.nofloat import PRECISION as P
    from soundrts.lib.resource import res
    from soundrts.world import World
    from soundrts.worldclient import DummyClient
    from soundrts.worldplayercomputer import Computer
    sys.argv = saved

config.mods = "crazyMod9beta10"
res.set_mods("crazyMod9beta10")
res.load_rules_and_ai()

MAP = ROOT / "mods" / "crazyMod9beta10" / "multi" / "z5.txt"
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 15
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 5

world = World([], SEED)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * P)
world._build_map()
clients = []
for i, fac in enumerate(["vermine", "robotique"], start=1):
    c = DummyClient("intermediate")
    c.faction = fac
    c.alliance = str(i)
    clients.append(c)
world.populate_map(clients, random_starts=False, equivalents=True)
comps = [
    p for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]
robot = next(c for c in comps if c.faction == "robotique")
zerg = next(c for c in comps if c.faction == "vermine")

from soundrts.worldunit import Soldier

prev_gold = None
prev_t = 0
next_report = 0
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    if world.time < next_report:
        continue
    next_report += 30000
    t = world.time / 1000
    resv = getattr(robot, "resources", None) or ()
    gold = resv[0] if len(resv) > 0 else 0
    wood = resv[1] if len(resv) > 1 else 0
    food = resv[2] if len(resv) > 2 else 0
    income = ""
    if prev_gold is not None:
        rate = (gold - prev_gold) / max(1.0, t - prev_t)
        income = f" gold_rate={rate:.1f}/s"
    prev_gold, prev_t = gold, t

    workers = list(getattr(robot, "_workers", ()) or ())
    by_res = {}
    for w in workers:
        idx = robot._worker_gather_resource_index(w)
        by_res[idx] = by_res.get(idx, 0) + 1
    arm = [u for u in robot.units
           if isinstance(u, Soldier) and not getattr(u, "is_a_building", False)]
    towers = [u for u in robot.units
              if getattr(u, "type_name", "") == "tour_laser"]
    goldminers = robot._known_ok_deposits()
    gold_dep = [d for d in goldminers
                if robot._target_resource_index(d) == 0]
    wood_dep = [d for d in goldminers
                if robot._target_resource_index(d) == 1]
    gold_qty = sum(getattr(d, "resource_qty", 0) or 0 for d in gold_dep)
    wood_qty = sum(getattr(d, "resource_qty", 0) or 0 for d in wood_dep)
    line = getattr(robot, "_line_nb", None)
    print(f"t={t:>6.0f}s g={gold:<7} w={wood:<7} f={food:<6} "
          f"workers={len(workers)} by_res={by_res} "
          f"army={len(arm)} towers={len(towers)}{income}")
    print(f"        deposits: gold_dep={len(gold_dep)} qty={gold_qty} "
          f"wood_dep={len(wood_dep)} qty={wood_qty} "
          f"line_nb={line} plan={getattr(robot, '_plan_line', None)!r}")
    # Worker orders: what are they actually doing?
    ok = {}
    for w in workers:
        o = w.orders[0] if w.orders else None
        k = getattr(o, "keyword", None) if o is not None else None
        ok[k] = ok.get(k, 0) + 1
    print(f"        worker orders: {ok}")
    # Which deposits do the workers know about at all?
    all_dep = list(robot.perception.union(robot.memory))
    dep_by_idx = {}
    for d in all_dep:
        idx = robot._target_resource_index(d)
        qty = getattr(d, "qty", None)
        if qty is None:
            qty = getattr(d, "resource_qty", None)
        dep_by_idx.setdefault(idx, []).append(
            (getattr(d, "type_name", "?"), qty,
             getattr(getattr(d, "place", None), "name", None)))
    for idx in sorted(dep_by_idx, key=lambda x: (x is None, x)):
        print(f"        dep idx={idx}: {dep_by_idx[idx][:6]}")
    # What is the AI's plan currently asking for?
    try:
        todo = robot._plan_next_get_token()
        print(f"        next token: {todo!r}")
    except Exception as e:
        print(f"        next token: ERR {e}")
