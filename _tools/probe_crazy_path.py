"""crazyMod: for the handle-bound attack, what does next_stage() return for a
unit walking toward the invisible hatchery?

If next_stage returns an exit whose other_side is blocked by enemy units /
buildings, the unit gets stuck.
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
zerg = world.players[0]

# Print the map grid once
print("MAP GRID (nb_columns=3, nb_lines=3):")
for sq in world.squares:
    print(f"  sq id={sq.id} col={sq.col} row={sq.row} at({sq.x},{sq.y}) "
          f"objs={len(sq.objects)} "
          f"exits={[ (e.other_side.place.id if e.other_side else None) for e in sq.exits ]}")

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
    B = notes[0]
    print(f"=== t={t/1000:.0f}s hatch at sq={B.place.id} hp={B.hp}")
    for u in robot.units:
        o = u.orders[0] if u.orders else None
        if o is None or getattr(o, "target", None) is not B:
            continue
        ns = u.next_stage(B)
        print(f"    {u.type_name} id={u.id} sq={u.place.id} "
              f"next_stage={getattr(ns,'other_side',None) and ns.other_side.place.id} "
              f"raw={ns!r}"[:220])
        # Path info
        from soundrts.worldroom import Square
        nxt, dist = u.place._shortest_path_to(B.place, u.airground_type, u.player)
        print(f"       shortest_path_to={nxt!r} dist={dist} "
              f"path_from_here={[p.id for p in [nxt]] if nxt else None}")
