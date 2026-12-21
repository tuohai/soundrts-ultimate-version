# -*- coding: utf-8 -*-
"""AoE2 jl3: where does the wood go, and why do the farms die?

Logs every build order the AI issues, the wood reserve it computes, and
every farm mode transition.
"""
from __future__ import annotations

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
    from soundrts.worldunit.worldcreature import Creature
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
names = {id(c): f"AI{i}" for i, c in enumerate(comps)}
print("START resources:", [list(c.resources) for c in comps])

# Log every build / train order issued by an AI worker.
_orig_take = Creature.take_order
BUILD_KEYS = ("build", "train", "research", "advance", "repair")


def take_order(self, order, *a, **k):
    try:
        if order and str(order[0]) in BUILD_KEYS:
            owner = getattr(self, "player", None)
            if owner in comps:
                print(
                    f"  t={world.time//1000:>4}s {names[id(owner)]} "
                    f"{order} wood={owner.resources[1]//1000} "
                    f"food={owner.resources[2]//1000} "
                    f"reserve={owner._plan_expensive_wood_reserve(ignore_age_defer=True)//1000}"
                )
    except Exception as e:
        print("  log err", e)
    return _orig_take(self, order, *a, **k)


Creature.take_order = take_order

farm_mode = {}
last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 30000:
        continue
    last[0] = t
    for c in comps:
        for u in getattr(c, "units", ()) or ():
            if getattr(u, "type_name", "") != "farm":
                continue
            key = (names[id(c)], id(u))
            mode = getattr(u, "current_production_mode", None)
            qty = getattr(u, "resource_qty", 0) // 1000
            prev = farm_mode.get(key)
            if prev is None or prev[0] != mode:
                print(
                    f"  t={t//1000:>4}s {names[id(c)]} FARM mode {prev and prev[0]} -> {mode} qty={qty}"
                )
            farm_mode[key] = (mode, qty)
    for c in comps:
        res = [x // 1000 for x in c.resources]
        print(
            f"t={t//1000:>4}s {names[id(c)]} res={res} "
            f"reserve={c._plan_expensive_wood_reserve(ignore_age_defer=True)//1000} "
            f"wcap={c._wood_gather_worker_cap(len(c._workers))} "
            f"ageup_food={c._age_up_needs_food()} saving={c._saving_food_for_age()} "
            f"keep_farms={c._should_keep_farms_producing()}"
        )
