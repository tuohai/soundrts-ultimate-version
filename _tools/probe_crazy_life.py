"""crazyMod: does the attacking unit survive the walk to the invisible
hatchery?  Track the lifetime of a unit carrying the handle-bound attack.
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
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 20
SEED = int(sys.argv[2]) if len(sys.argv) else 42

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

# Track min distance reached by any attacker to the hatchery.
BEST = {"d": 1e18, "t": 0, "id": None, "hp": None}
HIST = []
next_report = 0
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    notes = robot._hidden_building_notes_alive()
    if notes:
        B = notes[0]
        bp = B.place
        for u in robot.units:
            o = u.orders[0] if u.orders else None
            if o is None or getattr(o, "target", None) is not B:
                continue
            d = ((u.x - bp.x) ** 2 + (u.y - bp.y) ** 2) ** 0.5
            if d < BEST["d"]:
                BEST.update(d=d, t=t, id=u.id, hp=u.hp, typ=u.type_name)
    if t < next_report:
        continue
    next_report += 30000
    if not notes:
        print(f"=== t={t/1000:.0f}s  (no note)")
        continue
    B = notes[0]
    attackers = [u for u in robot.units
                 if u.orders and getattr(u.orders[0], "target", None) is B]
    print(f"=== t={t/1000:.0f}s hatch hp={B.hp} attackers={len(attackers)} "
          f"best_d={BEST['d']:.0f} (t={BEST['t']/1000:.0f}s {BEST.get('typ')} "
          f"hp={BEST.get('hp')})")
    print(f"    zerg_alive={len(zerg_units) if False else len([u for u in world.players[0].units])} "
          f"zerg_units_at_hatch={[u.type_name for u in world.players[0].units if getattr(u,'place',None) is B.place]}")
    # how many zerg defenders are alive overall
    zp = world.players[0]
    print(f"    zerg_total_units={len(zp.units)}")
