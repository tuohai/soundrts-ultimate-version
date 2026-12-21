"""crazyMod z5: what is the ROBOT AI spending its gold on?

The econ trace showed the robot burning ~160 000 gold every 30 s while its
gold mines produce ~16 000.  This probe totals the *cost* of every unit the
robot owns, per type, so we can see whether the drain comes from real units
or from buildings being built / rebuilt over and over.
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
    sys.argv = saved

config.mods = "crazyMod9beta10"
res.set_mods("crazyMod9beta10")
res.load_rules_and_ai()

MAP = ROOT / "mods" / "crazyMod9beta10" / "multi" / "z5.txt"
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 15
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 5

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
robot = next(
    p for p in world.players
    if getattr(p, "AI_type", None) == "intermediate"
    and p.faction == "robotique"
)

prev_counts = {}
prev_gold = None
next_report = 0
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    if world.time < next_report:
        continue
    next_report += 30000
    t = world.time / 1000
    resv = getattr(robot, "resources", None) or ()
    gold = resv[0] if len(resv) > 0 else 0

    counts = Counter(
        getattr(u, "type_name", "?") for u in robot.units
    )
    cost_of = {}
    for name in counts:
        uc = rules.unit_class(name)
        c = getattr(uc, "cost", None) or ()
        cost_of[name] = c[0] if c else 0

    print(f"t={t:>6.0f}s gold={gold:<9} line={getattr(robot, '_line_nb', None)}")
    for name in sorted(counts, key=lambda n: -counts[n]):
        delta = counts[name] - prev_counts.get(name, 0)
        print(f"    {name:<28} n={counts[name]:<4} "
              f"cost={cost_of[name]:<6} delta={delta:+d}")
    if prev_gold is not None:
        print(f"    --> gold spent this window: {prev_gold - gold}")
    prev_gold = gold
    prev_counts = dict(counts)
