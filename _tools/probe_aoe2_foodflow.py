"""AoE2 jl3: food income vs spending audit.

Instruments Player.store() and Player.pay() to attribute every food change:
harvested from farms vs spent on villagers.  Also tracks the total farm
stock, so a "food lost" can be told from "food never harvested".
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
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 20
SEED = int(sys.argv[3]) if len(sys.argv) > 3 else 42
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
    p for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]

# --- instrument store / pay ---------------------------------------------
from soundrts.worldplayerbase import Player  # noqa: E402

income = {}
spend = {}
store_calls = {}
_orig_store = Player.store
_orig_pay = Player.pay


def store(self, resource_type, qty, *a, **k):
    if self in comps and resource_type == "resource3":
        income[self.id] = income.get(self.id, 0) + int(qty)
        store_calls[self.id] = store_calls.get(self.id, 0) + 1
    return _orig_store(self, resource_type, qty, *a, **k)


def pay(self, cost, *a, **k):
    if self in comps and cost and len(cost) > 2 and cost[2]:
        spend[self.id] = spend.get(self.id, 0) + int(cost[2])
    return _orig_pay(self, cost, *a, **k)


Player.store = store
Player.pay = pay

prev = {}
last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 60000:
        continue
    last[0] = t
    for c in comps:
        r = list(getattr(c, "resources", ()) or ())
        food = r[2] if len(r) > 2 else 0
        farm_stock = sum(
            getattr(u, "resource_qty", 0)
            for u in getattr(c, "units", ()) or ()
            if getattr(u, "type_name", "") == "farm"
        )
        inc = income.get(c.id, 0)
        sp = spend.get(c.id, 0)
        p = prev.get(c.id)
        prev[c.id] = (inc, sp, food, farm_stock)
        if p is None:
            continue
        d_inc = (inc - p[0]) // 1000
        d_sp = (sp - p[1]) // 1000
        d_stock = (food - p[2]) // 1000
        d_farm = (farm_stock - p[3]) // 1000
        # expected: d_stock = d_inc - d_sp
        gap = d_inc - d_sp - d_stock
        print(f"t={t // 1000:5d} {getattr(c, 'faction', '?'):>8} "
              f"inc={d_inc:+4d} spend={d_sp:+4d} stock_d={d_stock:+4d} "
              f"gap={gap:+4d} farmstock_d={d_farm:+4d} food={food // 1000:4d} "
              f"vils={len(getattr(c, '_workers', ()) or ())}")
