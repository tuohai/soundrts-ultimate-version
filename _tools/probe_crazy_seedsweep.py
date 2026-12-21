"""crazyMod: sweep many seeds to check the anti-invisibility fix is robust.

Runs the stock ``z5`` map with the real source code for a list of seeds
and reports which ones clear the invisible Zerg base.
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
SEEDS = [int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else [42]

from soundrts.worldunit import Soldier

INVISIBLE = ("couveuse", "pouponniere", "termitiere", "laboratoire_larvaire",
             "fertiliseur_transgenetique")

results = []
for SEED in SEEDS:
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

    killed_at = None
    peak = 0
    for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
        world.update()
        arm = [u for u in robot.units if isinstance(u, Soldier) and not u.is_a_building]
        peak = max(peak, len(arm))
        inv = [u for u in zerg.units
               if u.is_a_building and u.type_name in INVISIBLE]
        if not inv:
            killed_at = world.time
            break

    inv_left = [(u.type_name, u.hp) for u in zerg.units
                if u.is_a_building and u.type_name in INVISIBLE]
    comp = Counter(u.type_name for u in robot.units)
    ok = killed_at is not None
    results.append((SEED, ok, killed_at, peak, inv_left, comp.get("tour_laser", 0)))
    print(f"seed={SEED:6d} {'PASS' if ok else 'FAIL'} "
          f"killed_s={(killed_at/1000) if killed_at else None} "
          f"peak_army={peak} towers={comp.get('tour_laser',0)} "
          f"left={inv_left}")

passed = sum(1 for r in results if r[1])
print(f"SUMMARY: {passed}/{len(results)} seeds passed "
      f"(within {MINUTES} minutes)")
