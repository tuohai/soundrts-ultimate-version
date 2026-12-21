"""crazyMod: instrument AttackOrder.execute for the handle-bound attack on
the invisible hatchery, to see why the unit never arrives.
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
    from soundrts.worldorders.movement import AttackOrder
sys.argv = saved

config.mods = "crazyMod9beta10"
res.set_mods("crazyMod9beta10")
res.load_rules_and_ai()

MAP = ROOT / "mods" / "crazyMod9beta10" / "multi" / "z5.txt"
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 6
SEED = int(sys.argv[2]) if len(sys.argv) else 42

LOG = []
_orig_execute = AttackOrder.execute


def _execute(self):
    tgt = getattr(self, "target", None)
    tn = getattr(tgt, "type_name", None)
    if tn == "couveuse":
        u = self.unit
        LOG.append(
            f"  exec {u.type_name} id={u.id} pos=({u.x},{u.y}) "
            f"sq={getattr(u.place,'id',None)} idle={u.is_idle} "
            f"near={u._near_enough_to_aim(tgt)} "
            f"act={type(getattr(u,'action',None)).__name__ if getattr(u,'action',None) else None} "
            f"imp={getattr(self,'is_imperative',None)} "
            f"target={tgt!r}"[:160]
        )
    return _orig_execute(self)


AttackOrder.execute = _execute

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

for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t % 10000 < 100:
        print(f"=== t={t/1000:.0f}s  (last {len(LOG)} execs)")
        for line in LOG[-6:]:
            print(line)
        LOG.clear()
