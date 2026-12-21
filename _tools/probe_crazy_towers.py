"""crazyMod z5: when does the ROBOT AI build tour_laser, and what is its army?

The plan asks for 35/22/38 tour_laser (16 gold each, pure defense).  The
deferral in ``_defense_building_deferred_for_need`` should skip those tokens
while the AI has fewer than ``_hidden_strike_force_min_units`` combat units.

This probe reports, for every laser tower the AI owns, the game time it
appeared and the army size at that moment -- so we can see whether the
deferral gate is doing its job.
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
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 25
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 42

# --- instrument: count deferral decisions -------------------------------
DECIDE = {"deferred": 0, "allowed": 0, "not_defense": 0}
_orig_defer = Computer._defense_building_deferred_for_need


def _defer(self, type_name):
    r = _orig_defer(self, type_name)
    if type_name == "tour_laser":
        DECIDE["deferred" if r else "allowed"] += 1
    return r


Computer._defense_building_deferred_for_need = _defer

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

from soundrts.worldunit import Soldier

INVISIBLE = ("couveuse", "pouponniere", "termitiere", "laboratoire_larvaire",
             "fertiliseur_transgenetique")


def army_size():
    return len([
        u for u in robot.units
        if isinstance(u, Soldier)
        and not getattr(u, "is_a_building", False)
        and not getattr(u, "is_inside", False)
        and getattr(u, "speed", 0) > 0
        and (getattr(u, "mdg", 0) or getattr(u, "rdg", 0))
    ])


seen_towers = set()
prev_towers = 0
next_report = 0
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    towers = [u for u in robot.units if getattr(u, "type_name", "") == "tour_laser"]
    if len(towers) > prev_towers:
        t = world.time / 1000
        print(f"t={t:>7.0f}s  towers {prev_towers} -> {len(towers)}  "
              f"army={army_size()}  "
              f"gold={robot.resources[0]}  line={robot._line_nb}")
        prev_towers = len(towers)
    if world.time < next_report:
        continue
    next_report += 60000
    t = world.time / 1000
    resv = robot.resources or ()
    print(f"  [t={t:>6.0f}s] gold={resv[0]:<9} wood={resv[1]:<9} "
          f"army={army_size()} towers={len(towers)} line={robot._line_nb} "
          f"plan={robot._plan[robot._line_nb] if robot._plan else None!r} "
          f"defer_stats={DECIDE}")
