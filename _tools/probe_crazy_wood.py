"""crazyMod: worker gather behaviour + detector/tower spending.

Measures (with the current source):
  * how many detectors the AI built (each costs 8 gold)
  * what the workers gather when the gold mines run out
  * the deposit quantities over time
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
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 42

from soundrts.worldunit import Soldier, Worker
from soundrts.worldresource import Deposit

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

created = Counter()
seen_ids = set()
next_report = 0
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    for u in robot.units:
        if u.id in seen_ids:
            continue
        seen_ids.add(u.id)
        created[u.type_name] += 1
    if world.time < next_report:
        continue
    next_report += 120000
    dep = {}
    for o in robot.perception.union(robot.memory):
        if isinstance(o, Deposit):
            dep[(getattr(o, "type_name", "?"),
                 getattr(getattr(o, "place", None), "name", "?"))] = o.qty
    workers = [u for u in robot.units if isinstance(u, Worker)]
    wk = Counter()
    for w in workers:
        for o in (getattr(w, "orders", ()) or ()):
            kw = getattr(o, "keyword", None)
            tgt = getattr(o, "target", None)
            tn = getattr(tgt, "type_name", None)
            if kw == "gather":
                wk[(tn, getattr(getattr(tgt, "place", None), "name", "?"))] += 1
            else:
                wk[(kw, None)] += 1
    print(f"t={world.time/1000:>6.0f}s res={robot.resources} "
          f"workers={len(workers)}")
    print(f"    deposits={dep}")
    print(f"    worker_targets={dict(wk)}")
    print(f"    created_detectors={created.get('capteur_mobile',0)} "
          f"towers={created.get('tour_laser',0)} "
          f"magnetique={created.get('tireur_magnetique',0)}")
