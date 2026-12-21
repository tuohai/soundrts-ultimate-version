# -*- coding: utf-8 -*-
"""AoE2 jl3: detail every gather-order reset (old target -> new target)."""
from __future__ import annotations

import collections
import logging
import os
import sys
import traceback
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
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 6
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

trans = collections.Counter()
orig = Creature.take_order


def take_order(self, order, *a, **k):
    try:
        if order and str(order[0]) == "gather" and getattr(self, "player", None) is c:
            st = traceback.extract_stack()
            site = "?"
            for fr in reversed(st[:-1]):
                if "worldplayercomputer" in (fr.filename or ""):
                    site = f"L{fr.lineno}:{fr.name}"
                    break
            cur = getattr(self, "orders", None)
            cur = cur[0] if cur else None
            old_t = getattr(cur, "target", None)
            old_desc = (
                f"{getattr(old_t, 'type_name', None)}/"
                f"{getattr(old_t, 'resource_type', None)}"
                f"@id{getattr(old_t, 'id', None)}"
                if old_t is not None
                else "None"
            )
            cargo = getattr(self, "cargo", None)
            new_id = order[1] if len(order) > 1 else None
            new_obj = None
            try:
                new_obj = self.player.get_object_by_id(new_id)
            except Exception:
                pass
            new_desc = (
                f"{getattr(new_obj, 'type_name', None)}/"
                f"{getattr(new_obj, 'resource_type', None)}@id{new_id}"
                if new_obj is not None
                else f"id{new_id}?"
            )
            trans[(site, old_desc, new_desc, str(cargo))] += 1
    except Exception:
        pass
    return orig(self, order, *a, **k)


Creature.take_order = take_order

for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()

print("\n=== gather order transitions (site, old -> new, cargo) ===")
for (site, old, new, cargo), v in trans.most_common(30):
    print(f"  {v:5d}  {site:32s} {old} -> {new}   cargo={cargo}")
