"""AoE2 jl3: what are the workers building / repairing, and how much wood goes where."""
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
    from soundrts.worldclient import DirectClient, DummyClient
    from soundrts.worldplayercomputer import Computer

sys.argv = saved

logging.disable(logging.WARNING)
config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()

MAPNAME = sys.argv[1] if len(sys.argv) > 1 else "jl3.txt"
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 10
SEED = int(sys.argv[3]) if len(sys.argv) > 3 else 42
WHICH = int(sys.argv[4]) if len(sys.argv) > 4 else 0
MAP = ROOT / "mods" / "aoe2" / "multi" / MAPNAME

world = World([], SEED)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * 1000)
world._build_map()


class _StubInterface:
    def queue_srv_event(self, *args, **kwargs):
        pass

    def __getattr__(self, name):
        return lambda *a, **k: None


human = DirectClient("idle_human", None)
human.faction = "britons"
human.alliance = "1"
human.interface = _StubInterface()
clients = [human]
for faction, alliance in [("franks", "2"), ("britons", "3"), ("franks", "4")]:
    c = DummyClient("intermediate")
    c.faction = faction
    c.alliance = alliance
    clients.append(c)
world.populate_map(clients, random_starts=False, equivalents=True)

comps = [
    p
    for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]
target = comps[WHICH]
print(f"watching {getattr(target, 'faction', '?')} id={target.id}")

from soundrts.worldunit.worldcreature import Creature

built = collections.Counter()
repair_ticks = collections.Counter()
prev_built = set()

_orig_take = Creature.take_order


def take_order(self, order, *a, **k):
    if getattr(self, "player", None) is target:
        kw = str(order[0])
        if kw == "build":
            built[str(order[1]) if len(order) > 1 else "?"] += 1
    return _orig_take(self, order, *a, **k)


Creature.take_order = take_order

for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    for u in getattr(target, "_workers", ()) or ():
        orders = getattr(u, "orders", None) or ()
        o = orders[0] if orders else None
        if getattr(o, "keyword", None) != "repair":
            continue
        tgt = getattr(o, "target", None)
        tn = getattr(tgt, "type_name", None) or "?"
        if getattr(tgt, "is_a_building_site", False) or hasattr(tgt, "hp_max"):
            tn = "site:" + tn
        repair_ticks[tn] += 1

print("build orders:", dict(built))
print("repair ticks by target:", dict(repair_ticks))
print("buildings now:", sorted(
    getattr(u, "type_name", "?")
    for u in target.units
    if getattr(u, "is_a_building", False)
))
print("building sites now:", sorted(
    getattr(u, "type_name", "?")
    for u in target.units
    if getattr(u, "is_a_building", False)
    and not getattr(u, "hp_max", 0)
) or "-")
print("workers:", len(getattr(target, "_workers", ()) or ()))
print("target farms:", target._target_resource_building_count(2))
