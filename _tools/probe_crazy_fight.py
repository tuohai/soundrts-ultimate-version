"""crazyMod: what do robot combat units do at the revealed hatchery square?"""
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
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 42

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


def dump(t):
    notes = robot._hidden_building_notes_alive()
    if not notes:
        return
    b = notes[0]
    bp = b.place
    perc = b in robot.perception
    known = robot.known_enemies(bp)
    print(f"--- t={t/1000:.0f}s hatchery={b.type_name} hp={b.hp} "
          f"place=({bp.x},{bp.y}) inPerception={perc} "
          f"known_enemies={[(k.type_name, k.hp) for k in known]}")
    for u in robot.units:
        if getattr(u, "is_a_building", False):
            continue
        up = getattr(u, "place", None)
        if up is None:
            continue
        d = int(((up.x - bp.x) ** 2 + (up.y - bp.y) ** 2) ** 0.5)
        if d > 20000:
            continue
        act = getattr(u, "action", None)
        an = type(act).__name__ if act is not None else "None"
        ords = ",".join(f"{o.keyword}:{getattr(o.target,'id',o.target)}"
                        for o in u.orders)
        print(f"    {u.type_name:<22} d={d:<7} act={an:<16} ord={ords:<26} "
              f"speed={getattr(u,'speed',0)}")


next_report = 0
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t < next_report:
        continue
    next_report += 30000
    dump(t)
