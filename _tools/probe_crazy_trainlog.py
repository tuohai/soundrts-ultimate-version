"""crazyMod: trace every train order the robot AI issues (seed 42)"""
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
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 10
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

# Trace train orders on the factories.
train_log = []
seen_orders = set()


def _watch():
    for u in robot.units:
        for o in getattr(u, "orders", ()) or ():
            if getattr(o, "keyword", None) != "train":
                continue
            key = (id(u), id(o))
            if key in seen_orders:
                continue
            seen_orders.add(key)
            train_log.append((world.time, u.type_name,
                              getattr(o, "type", None) and o.type.__name__,
                              getattr(o, "is_impossible", None)))


next_report = 0
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    _watch()
    if world.time < next_report:
        continue
    next_report += 60000
    # factory state
    facs = []
    for u in robot.units:
        if u.type_name == "usine_robotique":
            facs.append((getattr(u.place, "name", None), u.hp,
                         [(getattr(o, "keyword", None),
                           getattr(getattr(o, "type", None), "__name__", None),
                           getattr(o, "is_impossible", None))
                          for o in getattr(u, "orders", ()) or ()]))
    print(f"t={world.time/1000:>5.0f}s gold={robot.resources[0]:>8} "
          f"line={robot._line_nb} '{robot._plan[robot._line_nb]}'")
    print(f"    nb(tireur_magnetique)={robot.nb('tireur_magnetique')} "
          f"future={robot.future_nb('tireur_magnetique')} "
          f"nb(canon_magnetique)={robot.nb('canon_magnetique')} "
          f"future={robot.future_nb('canon_magnetique')}")
    for f in facs:
        print(f"    factory {f}")

print("=== train orders issued ===")
c = Counter((t[1], t[2], t[3]) for t in train_log)
for k, v in c.most_common(20):
    print(f"  {k}: {v}")
print("total:", len(train_log))
print("first 25:")
for t in train_log[:25]:
    print(f"  t={t[0]/1000:.1f}s {t[1]} train {t[2]} impossible={t[3]}")
