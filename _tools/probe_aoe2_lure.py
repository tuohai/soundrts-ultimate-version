"""AoE2 jl3: trace the boar-lure lifecycle step by step.

For every worker that has ``_lure_animal`` set, print its hp, the boar's hp
and position, and whether it is running home.  When the villager dies, report
where it was relative to the drop-off place.
"""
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
    from soundrts.definitions import VIRTUAL_TIME_INTERVAL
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
MINUTES = float(sys.argv[2]) if len(sys.argv) > 2 else 12
SEED = int(sys.argv[3]) if len(sys.argv) > 3 else 42
MAP = ROOT / "mods" / "aoe2" / "multi" / MAPNAME


class _StubInterface:
    def queue_srv_event(self, *args, **kwargs):
        pass

    def __getattr__(self, name):
        return lambda *a, **k: None


world = World([], SEED)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * 1000)
world._build_map()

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
comp_index = {id(c): i for i, c in enumerate(comps)}

from soundrts.worldunit.worldcreature import Creature

_orig_die = Creature.die
deaths = []


def die(self, attacker=None, *a, **k):
    pre_hp = getattr(self, "hp", None)
    pre_lure = getattr(self, "_lure_animal", None)
    pre_run = getattr(self, "_lure_run_home", None)
    r = _orig_die(self, attacker, *a, **k)
    try:
        ci = comp_index.get(id(getattr(self, "player", None)))
        if ci is not None:
            deaths.append((world.time, ci, self, attacker, pre_hp, pre_lure, pre_run))
    except Exception:
        pass
    return r


Creature.die = die

# patch take_order to spot the lure start
_orig_take = Creature.take_order
lure_starts = []


def take_order(self, order, *a, **k):
    r = _orig_take(self, order, *a, **k)
    try:
        ci = comp_index.get(id(getattr(self, "player", None)))
        if ci is not None and order and str(order[0]) == "attack":
            tn = getattr(self, "type_name", "?")
            if "villager" in tn or tn == "peasant":
                tgt = None
                try:
                    tgt = self.player.get_object_by_id(order[1])
                except Exception:
                    pass
                if getattr(tgt, "type_name", None) == "boar":
                    lure_starts.append(
                        (world.time, ci, self, tgt, getattr(self, "_lure_animal", None))
                    )
    except Exception:
        pass
    return r


Creature.take_order = take_order

SQ = world.square_width
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()

print(f"=== {MAPNAME} {MINUTES}min ===")
print(f"boar attack orders by villagers: {len(lure_starts)}")
for t, ci, w, boar, lure in lure_starts:
    print(f"  t={t // 1000:>4}s AI{ci} {w.type_name} hp={getattr(w, 'hp', '?')} "
          f"boar_hp={getattr(boar, 'hp', '?')} lure_set={lure is not None}")

print()
print("AI villager deaths:")
for t, ci, u, atk, hp, lure, run in deaths:
    tn = getattr(u, "type_name", "?")
    if "villager" not in tn and tn != "peasant":
        continue
    print(f"  t={t // 1000:>4}s AI{ci} {tn} hp={hp} "
          f"killed_by={getattr(atk, 'type_name', '?')} "
          f"had_lure={lure is not None} run_home={run}")
