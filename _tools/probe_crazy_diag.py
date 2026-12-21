"""crazyMod: diagnose a failing seed (default 3).

Reports the AI's state at the end of the run: army, gold, plan line, the
enemy presence, and whether the strike group ever committed.
"""
from __future__ import annotations

import os
import sys
import warnings
from collections import Counter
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
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 30
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 3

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
comps = [
    p for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]
robot = next(c for c in comps if c.faction == "robotique")
zerg = next(c for c in comps if c.faction == "vermine")

INVISIBLE = ("couveuse", "pouponniere", "termitiere", "laboratoire_larvaire",
             "fertiliseur_transgenetique")

_orig = Computer._order_attack_hidden_buildings
stats = Counter()


def _logged(self, units):
    targets = self._hidden_enemy_attack_targets()
    if targets:
        stats["attempt"] += 1
        ready = self._hidden_enemy_strike_group_ready(units, targets)
        stats["ready" if ready else "blocked"] += 1
        if not ready:
            planes = {}
            for u in units:
                planes.setdefault(getattr(u, "airground_type", None) or "ground", []).append(u)
            for plane, g in planes.items():
                force = sum(int(getattr(u, "menace", 0) or 0) for u in g)
                th = self._hidden_enemy_route_threat(g[0], targets[0].place)
                print(f"  BLOCK t={self.world.time/1000:>7.1f}s plane={plane} "
                      f"n={len(g)} force={force} threat={th}")
    return _orig(self, units)


Computer._order_attack_hidden_buildings = _logged

next_report = 0
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    if world.time >= next_report:
        next_report += 180000
        arm = [u for u in robot.units if isinstance(u, Soldier) and not u.is_a_building]
        print(f"t={world.time/1000:>6.0f}s army={len(arm):3d} "
              f"line={robot._line_nb} '{robot._plan[robot._line_nb]}' "
              f"gold={robot.resources[0]} "
              f"at={dict(Counter(getattr(u.place,'name',None) for u in arm))} "
              f"enemy_presence={[getattr(p,'name',None) for p in robot._enemy_presence]}")

inv_left = [(u.type_name, u.hp) for u in zerg.units
            if u.is_a_building and u.type_name in INVISIBLE]
print(f"DIAG seed={SEED} left={inv_left} stats={dict(stats)}")
print(f"  detected={[u.type_name for u in zerg.units if u in robot.detected_units]}")
print(f"  revealed={len(getattr(robot,'revealed_units',()) or ())} "
      f"suspects={len(getattr(robot,'_hidden_base_suspects',{}) or {})}")
