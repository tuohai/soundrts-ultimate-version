"""crazyMod: does the robot AI reliably finish the invisible Zerg base?

Runs the vermine-vs-robotique headless match over several seeds and reports
whether the invisible hatchery was destroyed (and when).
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
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 30
SEEDS = [int(s) for s in sys.argv[2].split(",")] if len(sys.argv) > 2 else [42, 7, 99, 1234]

INVISIBLE = ("couveuse", "pouponniere", "termitiere", "laboratoire_larvaire",
             "fertiliseur_transgenetique")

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
        p
        for p in world.players
        if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
    ]
    robot = next(c for c in comps if c.faction == "robotique")
    zerg = next(c for c in comps if c.faction == "vermine")

    first_detect = None
    killed_at = None
    had_sweep = False
    for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
        world.update()
        t = world.time
        if robot._sweeping_for_hidden_enemy():
            had_sweep = True
        inv = [u for u in zerg.units
               if u.is_a_building and u.type_name in INVISIBLE]
        if inv and any(h in robot.detected_units for h in inv):
            if first_detect is None:
                first_detect = t
        if first_detect is not None and not inv:
            killed_at = t
            break

    inv_left = [(u.type_name, u.hp) for u in zerg.units
                if u.is_a_building and u.type_name in INVISIBLE]
    print(
        f"seed={SEED:<6} sweep={str(had_sweep):<5} "
        f"detect_s={(first_detect/1000) if first_detect else None} "
        f"killed_s={(killed_at/1000) if killed_at else None} "
        f"invisible_left={inv_left} zerg_total={len(zerg.units)}"
    )
    sys.stdout.flush()
