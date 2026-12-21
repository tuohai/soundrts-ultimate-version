"""crazyMod: diagnose the seed=3 detector standoff.

The AI never detects the invisible base: ``detected=[]`` and
``suspects=0``.  This probe prints, every 60s, the state of the sweep:
the detectors, their assignments, the sweep targets, the route safety
verdict for each (detector, target) pair, and the suspect squares.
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
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 15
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

next_report = 0
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    if world.time < next_report:
        continue
    next_report += 60000
    det = [u for u in robot.units
           if getattr(u, "is_a_detector", False) and not getattr(u, "is_a_building", False)]
    sus = robot._hidden_base_suspect_places()
    sus = sus if isinstance(sus, (list, tuple)) else []
    targets = robot._hidden_enemy_sweep_targets()
    targets = targets if isinstance(targets, (list, tuple)) else []
    notes = robot._hidden_building_notes_alive()
    notes = notes if isinstance(notes, (list, tuple)) else []
    print(f"--- t={world.time/1000:.0f}s gold={getattr(robot,'gold','?')} "
          f"army={len([u for u in robot.units if isinstance(u, Soldier) and not u.is_a_building])} "
          f"det_alive={len(det)} sweep_active={getattr(robot,'_hidden_enemy_sweep_active',None)}")
    print(f"    detectors={[(u.type_name, getattr(u.place,'name',None), getattr(u,'airground_type','ground')) for u in det]}")
    print(f"    suspects={[(getattr(s,'name',None)) for s in sus]} "
          f"notes={[(getattr(n,'type_name',None), getattr(getattr(n,'place',None),'name',None)) for n in notes]}")
    print(f"    targets={[(getattr(s,'name',None)) for s in targets]}")
    for u in det:
        for t in targets:
            try:
                safe = robot._detector_route_is_safe(u, t)
            except Exception as e:
                safe = f"ERR {e}"
            try:
                path = robot._unit_path(u, t, places=True) or []
            except Exception:
                path = []
            print(f"      {u.type_name}@{getattr(u.place,'name',None)} -> {getattr(t,'name',None)} "
                  f"safe={safe} path={[getattr(p,'name',None) for p in path]}")

world.update()
