# -*- coding: utf-8 -*-
"""AoE2 jl3: attribute gather-order churn to the issuing code path."""
from __future__ import annotations

import collections
import logging
import os
import sys
import warnings
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

saved = sys.argv
sys.argv = [saved[0] if saved else "probe"]
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    from soundrts import config
    from soundrts.definitions import VIRTUAL_TIME_INTERVAL, rules
    from soundrts.lib.resource import res
    from soundrts.world import World
    from soundrts.worldclient import DummyClient
    from soundrts.worldplayercomputer import Computer
    from soundrts.worldunit.worldcreature import Creature
sys.argv = saved

logging.disable(logging.WARNING)
config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()

MAPNAME = sys.argv[1] if len(sys.argv) > 1 else "jl3.txt"
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 12
SEED = int(sys.argv[3]) if len(sys.argv) > 3 else 42
WHICH = int(sys.argv[4]) if len(sys.argv) > 4 else 0
MAP = ROOT / "mods" / "aoe2" / "multi" / MAPNAME

world = World([], SEED)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * 1000)
world._build_map()

p1 = DummyClient("intermediate")
p1.faction = "britons"
p1.alliance = "1"
p2 = DummyClient("intermediate")
p2.faction = "franks"
p2.alliance = "2"
world.populate_map([p1, p2], random_starts=False, equivalents=True)

comps = [
    x for x in world.players
    if isinstance(x, Computer) and getattr(x, "AI_type", None) == "intermediate"
]
c = comps[WHICH]
print("faction:", getattr(c, "faction", "?"))

marker = ["?"]
stats = collections.Counter()

for meth in (
    "_send_workers_toward_resources",
    "_idle_workers_gather",
    "_dispatch_workers_to_farm_engine_wood",
    "_choose_gather_target",
    "_send_worker_toward_known_wood",
    "_send_worker_to_scout_for_wood",
    "_maintain_resource_buildings",
    "_maintain_resource_pickups",
):
    orig = getattr(Computer, meth, None)
    if orig is None:
        continue

    def make(orig=orig, meth=meth):
        def wrapper(self, *a, **k):
            if self is c:
                marker[0] = meth
                stats["CALL " + meth] += 1
            return orig(self, *a, **k)

        return wrapper

    setattr(Computer, meth, make())

orig_take = Creature.take_order


def take_order(self, order, *a, **k):
    try:
        if order and str(order[0]) == "gather":
            owner = getattr(self, "player", None)
            if owner is c:
                stats["ORDER " + marker[0]] += 1
    except Exception:
        pass
    return orig_take(self, order, *a, **k)


Creature.take_order = take_order

for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()

for k, v in stats.most_common(40):
    print(f"{v:6d}  {k}")
