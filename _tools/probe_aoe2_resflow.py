"""AoE2 jl3: full resource-flow audit (gold / wood / food).

Per minute, per AI: income and spending per resource, the number of
workers assigned to each resource, and the number of *depleted* farms.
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

from soundrts.worldplayerbase import Player  # noqa: E402

income = {}
spend = {}
_orig_store = Player.store
_orig_pay = Player.pay

RES_IDX = {"resource1": 0, "resource2": 1, "resource3": 2}


def store(self, resource_type, qty, *a, **k):
    if self in comps:
        i = RES_IDX.get(resource_type)
        if i is not None:
            income.setdefault(self.id, [0, 0, 0])[i] += int(qty)
    return _orig_store(self, resource_type, qty, *a, **k)


def pay(self, cost, *a, **k):
    if self in comps and cost:
        for i, v in enumerate(cost[:3]):
            if v:
                spend.setdefault(self.id, [0, 0, 0])[i] += int(v)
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
        inc = income.get(c.id, [0, 0, 0])
        sp = spend.get(c.id, [0, 0, 0])
        p = prev.get(c.id)
        prev[c.id] = (list(inc), list(sp), list(r))
        if p is None:
            continue
        d_inc = [(inc[i] - p[0][i]) // 1000 for i in range(3)]
        d_sp = [(sp[i] - p[1][i]) // 1000 for i in range(3)]
        # worker assignment per resource
        assign = {0: 0, 1: 0, 2: 0}
        other = 0
        for u in getattr(c, "_workers", ()) or ():
            orders = getattr(u, "orders", None) or ()
            o = orders[0] if orders else None
            kw = getattr(o, "keyword", None)
            if kw == "gather":
                idx = c._target_resource_index(getattr(o, "target", None))
                if idx in assign:
                    assign[idx] += 1
                else:
                    other += 1
            elif kw:
                other += 1
        farms = [
            getattr(u, "resource_qty", 0) // 1000
            for u in getattr(c, "units", ()) or ()
            if getattr(u, "type_name", "") == "farm"
        ]
        empty = sum(1 for q in farms if q <= 0)
        print(f"t={t // 1000:5d} {getattr(c, 'faction', '?'):>8} "
              f"inc(g/w/f)={d_inc[0]:+4d}/{d_inc[1]:+4d}/{d_inc[2]:+4d} "
              f"sp={d_sp[0]:+4d}/{d_sp[1]:+4d}/{d_sp[2]:+4d} "
              f"stock={r[0]//1000:4d}/{r[1]//1000:4d}/{r[2]//1000:4d} "
              f"workers(g/w/f)={assign[0]}/{assign[1]}/{assign[2]} other={other} "
              f"farms={farms} empty={empty} vils={len(getattr(c, '_workers', ()) or ())}")
