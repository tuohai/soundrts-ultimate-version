"""crazyMod: where do the AI's attackers die on the way to the hatchery?

Logs each unit that ever held the handle-bound attack order: its square
sequence, hp, and whether it died.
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
zerg = world.players[0]

SEEN = {}
LOG = []
next_report = 0
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    # Track all robot combat units
    for u in robot.units:
        if getattr(u, "is_a_building", False):
            continue
        rec = SEEN.setdefault(u.id, {"type": u.type_name, "sq": [], "hp": [],
                                     "dead": False})
        rec["sq"].append((round(t / 1000), getattr(u.place, "id", None)))
        rec["hp"].append(u.hp)
    if t < next_report:
        continue
    next_report += 30000
    # Deaths: units in robot.units vs. recorded
    alive_ids = {u.id for u in robot.units}
    dead = [(i, r) for i, r in SEEN.items() if not r["dead"] and i not in alive_ids]
    for i, r in dead:
        r["dead"] = True
        r["died_at"] = round(t / 1000)
    # print attackers
    notes = robot._hidden_building_notes_alive()
    att = []
    for u in robot.units:
        o = u.orders[0] if u.orders else None
        if o is not None and notes and getattr(o, "target", None) is notes[0]:
            att.append(u)
    print(f"=== t={t/1000:.0f}s attackers={len(att)} dead_total={len(dead)}")
    for u in att[:3]:
        rec = SEEN.get(u.id, {})
        print(f"    {u.type_name} id={u.id} sq={getattr(u.place,'id',None)} hp={u.hp} "
              f"sqpath={rec.get('sq', [])[-8:]}")
    for i, r in dead[-4:]:
        print(f"    DEAD {r['type']} id={i} died_at={r.get('died_at')} "
              f"sqpath={r['sq'][-8:]} hp={r['hp'][-1] if r['hp'] else None}")

# Final summary of who died and where
print("\n--- deaths by (type, last square) ---")
from collections import Counter
c = Counter()
for i, r in SEEN.items():
    if r.get("dead"):
        c[(r["type"], r["sq"][-1][1] if r["sq"] else None)] += 1
for k, v in c.most_common(20):
    print(f"  {k}: {v}")
print("\n--- survivors by (type, square) ---")
c2 = Counter()
for i, r in SEEN.items():
    if not r.get("dead"):
        c2[(r["type"], r["sq"][-1][1] if r["sq"] else None)] += 1
for k, v in c2.most_common(20):
    print(f"  {k}: {v}")
