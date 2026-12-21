"""crazyMod: exact copy of probe_crazy_seeds.py + end-of-run diagnostics.

The import block and the simulation loop are byte-identical to
probe_crazy_seeds.py on purpose: the outcome depends on the iteration order
of id()-keyed sets, which depends on allocation addresses, so any change to
the code *before* the end of the run changes the outcome.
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

    # ---- end-of-run diagnostics (does not affect the run above) ----
    if inv_left:
        print("  --- DIAG ---")
        print(f"  t={world.time/1000:.0f}s")
        print(f"  robot units: {len(robot.units)}")
        from collections import Counter
        print(f"  robot by type: {Counter(u.type_name for u in robot.units)}")
        print(f"  robot army places: "
              f"{Counter(getattr(u.place, 'id', None) for u in robot.units)}")
        print(f"  detectors: "
              f"{[(u.type_name, getattr(u.place, 'id', None)) for u in robot._sweep_detector_units()]}")
        print(f"  notes alive: "
              f"{[(b.type_name, getattr(b.place, 'id', None), b.hp) for b in robot._hidden_building_notes_alive()]}")
        print(f"  suspects: {[getattr(p, 'id', None) for p in robot._hidden_base_suspect_places()]}")
        print(f"  sweep targets: {[getattr(p, 'id', None) for p in robot._hidden_enemy_sweep_targets()]}")
        print(f"  needs_sweep={robot._hidden_enemy_needs_sweep()} "
              f"sweeping={robot._sweeping_for_hidden_enemy()}")
        print(f"  strike units: {[u.type_name for u in robot._hidden_enemy_strike_units()]}")
        print(f"  perceived enemy buildings: "
              f"{[b.type_name for b in robot._perceived_enemy_buildings()]}")
        print(f"  zerg all units: {Counter(u.type_name for u in zerg.units)}")
        print(f"  zerg building places: "
              f"{[(u.type_name, getattr(u.place, 'id', None), u.hp) for u in zerg.units if u.is_a_building]}")
        print(f"  revealed_units: "
              f"{[(u.type_name, getattr(u, 'place', None) and u.place.id) for u in robot.revealed_units]}")
    sys.stdout.flush()
