"""crazyMod: instrument the hidden-building attack pipeline tick by tick.

Shows, for a window of time after the hatchery is revealed:
  * len(_idle_fighters)
  * what _send_units does to each unit (cancel_all_orders?)
  * what _order_attack_hidden_buildings does
  * the resulting head order of each combat unit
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
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 8
SEED = int(sys.argv[2]) if len(sys.argv) else 42

TRACE = []
_orig_send = Computer._send_units
_orig_order = Computer._order_attack_hidden_buildings
_orig_eventually = Computer._eventually_attack

EV = {"on": False}


def _send(self, units, place):
    if not EV["on"]:
        return _orig_send(self, units, place)
    TRACE.append(f"  _send_units n={len(units)}")
    return _orig_send(self, units, place)


def _order(self, units):
    if not EV["on"]:
        return _orig_order(self, units)
    n = _orig_order(self, units)
    TRACE.append(f"  _order_attack_hidden_buildings n_in={len(units)} issued={n}")
    return n


def _eventually(self, places):
    if not EV["on"]:
        return _orig_eventually(self, places)
    TRACE.append(f"  _eventually_attack places={len(places)}")
    return _orig_eventually(self, places)


Computer._send_units = _send
Computer._order_attack_hidden_buildings = _order
Computer._eventually_attack = _eventually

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

next_report = 0
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t < next_report:
        continue
    next_report += 30000
    notes = robot._hidden_building_notes_alive()
    if not notes:
        continue
    EV["on"] = True
    TRACE.clear()
    idle = list(robot._idle_fighters)
    print(f"=== t={t/1000:.0f}s idleF={len(idle)} "
          f"combat_total={len([u for u in robot.units if not getattr(u,'is_a_building',False) and (getattr(u,'mdg',0) or getattr(u,'rdg',0))])} "
          f"enemyMenace@hatch={robot.enemy_menace(notes[0].place)}")
    # run one AI play step manually to capture the trace
    try:
        robot.play()
    except Exception as e:
        print("   play error:", e)
    for line in TRACE[:20]:
        print(line)
    EV["on"] = False
    # Show head orders of combat units
    for u in robot.units:
        if getattr(u, "is_a_building", False):
            continue
        if not (getattr(u, "mdg", 0) or getattr(u, "rdg", 0)):
            continue
        o = u.orders[0] if u.orders else None
        tgt = getattr(o, "target", None)
        tn = getattr(tgt, "type_name", None)
        print(f"      {u.type_name} id={u.id} sq={getattr(u.place,'id',None)} "
              f"ord={getattr(o,'keyword',None)} tgt={tn} "
              f"n={len(u.orders)} imp={getattr(o,'is_imperative',None)}")
