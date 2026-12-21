"""crazyMod: trace the sweep target assignments for a seed.

Prints, every 30s, the sweep target list and each detector's assignment,
so the effect of the reachability-aware assignment can be compared.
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
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 15
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 5

_orig_assign = Computer._sweep_assignment_for


def _traced_assign(self, detector, targets):
    result = _orig_assign(self, detector, targets)
    try:
        assign = getattr(self, "_sweep_assignments", {}) or {}
        taken = {
            getattr(v, "name", None)
            for k, v in assign.items()
            if k != id(detector)
        }
        safe = []
        for t in targets:
            try:
                ok = self._detector_route_is_safe(detector, t)
            except Exception:
                ok = "?"
            safe.append(f"{getattr(t,'name',None)}:{ok}")
        print(f"    [{self.faction}] assign {getattr(detector,'type_name','?')}"
              f"@{getattr(getattr(detector,'place',None),'name',None)}"
              f" -> {getattr(result,'name',None)} "
              f"(targets={safe} "
              f"taken={sorted(x for x in taken if x)})")
    except Exception as e:
        print("    assign trace failed:", e)
    return result


Computer._sweep_assignment_for = _traced_assign

from soundrts.worldunit import Soldier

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
players = list(world.players)
robot = next(
    c for c in players
    if isinstance(c, Computer) and getattr(c, "AI_type", None) == "intermediate"
    and c.faction == "robotique"
)
zerg = next(
    c for c in players
    if isinstance(c, Computer) and getattr(c, "AI_type", None) == "intermediate"
    and c.faction == "vermine"
)

next_report = 0
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    if world.time < next_report:
        continue
    next_report += 30000
    arm = [u for u in robot.units if isinstance(u, Soldier) and not u.is_a_building]
    notes = robot._hidden_building_notes_alive()
    print(f"t={world.time/1000:>6.0f}s army={len(arm)} "
          f"notes={[(n.type_name, getattr(n.place, 'name', None)) for n in notes]} "
          f"sus={[getattr(s, 'name', None) for s in robot._hidden_base_suspect_places()]}")
