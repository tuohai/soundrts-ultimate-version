"""crazyMod z5: diagnose the ROBOT AI's get-line stalls precisely.

For the current plan line, report every token:
  owned / pending / missing, the maker, whether the maker is owned or
  buildable, and the requirement chain (what is still missing).

This turns "the plan is stuck" into "the plan is stuck *because* X".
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
    sys.argv = saved

config.mods = "crazyMod9beta10"
res.set_mods("crazyMod9beta10")
res.load_rules_and_ai()

MAP = ROOT / "mods" / "crazyMod9beta10" / "multi" / "z5.txt"
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 25
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 42
ONLY = sys.argv[3] if len(sys.argv) > 3 else None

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
robot = next(
    p for p in world.players
    if getattr(p, "AI_type", None) == "intermediate"
    and p.faction == "robotique"
)


def req_status(name):
    uc = rules.unit_class(name)
    if uc is None:
        return f"{name}: NO CLASS"
    out = []
    for req in getattr(uc, "requirements", ()) or ():
        have = robot.nb(req)
        if not have:
            # is the requirement reachable?
            out.append(f"need {req}(have 0)")
    return ", ".join(out) if out else "req ok"


def token_report(name, n):
    have = robot.nb(name)
    pend = robot.future_nb(name)
    makers = rules.get_makers(name)
    mstat = []
    for m in makers:
        mh = robot.nb(m)
        buildable = m in robot._worker_buildable_type_names()
        mstat.append(f"{m}(own={mh},buildable={buildable})")
    uc = rules.unit_class(name)
    cost = getattr(uc, "cost", None) if uc else None
    gold_cost = cost[0] if cost else 0
    have_gold = robot.resources[0] if robot.resources else 0
    money = "ok" if have_gold >= gold_cost else f"SHORT({have_gold}<{gold_cost})"
    return (f"{name} x{n}: own={have} pend={pend} missing={max(0, n - have - pend)} "
            f"gold={gold_cost} {money} req[{req_status(name)}] "
            f"makers[{','.join(mstat) or 'none'}]")


last_line = None
next_report = 0
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    line = robot._line_nb
    if line == last_line:
        if world.time < next_report:
            continue
    last_line = line
    next_report = world.time + 60000
    plan_line = robot._plan[line] if robot._plan else ""
    if ONLY and ONLY not in plan_line:
        continue
    t = world.time / 1000
    print(f"[t={t:.0f}s] line={line} {plan_line!r}")
    toks = plan_line.split()[1:] if plan_line.startswith("get ") else []
    n = 1
    for tok in toks:
        if tok.isdigit():
            n = int(tok)
            continue
        try:
            print("     ", token_report(robot.equivalent(tok), n))
        except Exception as e:
            print("      ERR", tok, e)
        n = 1
    # what buildings does the AI own that could be the missing maker?
    owned = sorted({getattr(u, "type_name", "?") for u in robot.units
                    if getattr(u, "is_a_building", False)})
    print(f"      owned_buildings={owned}")
