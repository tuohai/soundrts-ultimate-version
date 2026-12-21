"""AoE2 jl3: precise timing of ONE villager's food gather cycle.

For every villager on a farm we log every order/mode transition with the
world time, so we can see exactly how long the walk to the farm, the
harvest itself and the walk back take.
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
sys.argv = saved

logging.disable(logging.WARNING)
config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()

MAPNAME = sys.argv[1] if len(sys.argv) > 1 else "jl3.txt"
MINUTES = float(sys.argv[2]) if len(sys.argv) > 2 else 5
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

SW = world.square_width
print(f"square_width={SW} units/tile, VIRTUAL_TIME_INTERVAL={VIRTUAL_TIME_INTERVAL}ms")

# Track each worker's (keyword, mode, target-id) and log transitions.
last = {}
DUR = {}
DEAD = {}


def vil(u):
    tn = getattr(u, "type_name", "") or ""
    return "villager" in tn or tn in ("peasant", "herdsman")


for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    for ci, c in enumerate(comps):
        for u in getattr(c, "units", ()) or ():
            if getattr(u, "is_a_building", False) or not vil(u):
                continue
            orders = getattr(u, "orders", None) or ()
            if not orders:
                key = ("idle",)
            else:
                o = orders[0]
                kw = getattr(o, "keyword", "?")
                if kw == "gather":
                    tgt = getattr(o, "target", None)
                    idx = c._target_resource_index(tgt)
                    rn = {0: "gold", 1: "wood", 2: "food"}.get(idx, "other")
                    key = (f"g_{rn}", getattr(o, "mode", None),
                           getattr(tgt, "type_name", None),
                           getattr(tgt, "id", None))
                else:
                    key = (kw,)
            k = id(u)
            if last.get(k) != key:
                last[k] = key
                DEAD.setdefault(ci, []).append((t, key))
    # also track cargo on food gatherers
    if t % 30000 == 0:
        for ci, c in enumerate(comps):
            for u in getattr(c, "units", ()) or ():
                if getattr(u, "is_a_building", False) or not vil(u):
                    continue
                cargo = getattr(u, "cargo", None)
                orders = getattr(u, "orders", None) or ()
                mode = getattr(orders[0], "mode", None) if orders else None
                tgt = getattr(orders[0], "target", None) if orders else None
                if cargo or mode in ("gather", "bring_back"):
                    pass

# Summarise durations per (resource, mode) across all transitions.
agg = {}
for ci, lst in DEAD.items():
    for i, (t, key) in enumerate(lst):
        nxt = lst[i + 1][0] if i + 1 < len(lst) else t
        dur = nxt - t
        if key[0].startswith("g_"):
            agg.setdefault((key[0], key[1]), []).append(dur)
        else:
            agg.setdefault((key[0],), []).append(dur)

for k, v in sorted(agg.items(), key=lambda x: -sum(x[1])):
    v = [x for x in v if x > 0]
    if not v:
        continue
    v.sort()
    print(f"   {str(k):<34} n={len(v):<5} total={sum(v)/1000.0:7.1f}s "
          f"median={v[len(v)//2]/1000.0:6.1f}s max={v[-1]/1000.0:7.1f}s")
