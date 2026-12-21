"""AoE2 jl3: instrument ONE food gather order to see where the time goes.

Logs every mode transition of a villager's gather order on a farm: how long
it walks to the farm, how long it actually harvests, how long it walks back,
and where it deposits.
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
MINUTES = float(sys.argv[2]) if len(sys.argv) > 2 else 6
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

# Track per-worker time spent in each gather mode + target, and how much food
# was actually deposited.
state = {}
events = []


def worker_key(u):
    return id(u)


for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    for ci, c in enumerate(comps):
        for u in getattr(c, "units", ()) or ():
            if getattr(u, "is_a_building", False):
                continue
            tn = getattr(u, "type_name", "") or ""
            if "villager" not in tn and tn not in ("peasant", "herdsman"):
                continue
            orders = getattr(u, "orders", None) or ()
            k = worker_key(u)
            st = state.setdefault(k, {"t": world.time, "mode": None, "tot": {}})
            dt = world.time - st["t"]
            st["t"] = world.time
            if not orders:
                key = ("idle",)
            else:
                o = orders[0]
                kw = getattr(o, "keyword", "?")
                if kw == "gather":
                    tgt = getattr(o, "target", None)
                    idx = c._target_resource_index(tgt)
                    rn = {0: "gold", 1: "wood", 2: "food"}.get(idx, "other")
                    key = (f"g_{rn}", getattr(tgt, "type_name", None),
                           getattr(o, "mode", None))
                else:
                    key = (kw,)
            st["tot"][key] = st["tot"].get(key, 0) + dt

for ci, c in enumerate(comps):
    print(f"--- AI{ci} {c.faction} ---")
    per = {}
    for u in getattr(c, "units", ()) or ():
        k = worker_key(u)
        if k not in state:
            continue
        for key, dt in state[k]["tot"].items():
            per[key] = per.get(key, 0) + dt
    for key, dt in sorted(per.items(), key=lambda x: -x[1]):
        print(f"   {str(key):<52} {dt / 1000.0:8.1f}s")
    units = list(getattr(c, "units", ()) or ())
    farms = [u for u in units if getattr(u, "type_name", "") == "farm"]
    for f in farms:
        p = f.place
        print(f"   farm at ({p.x},{p.y}) qty={f.resource_qty} "
              f"mode={getattr(f, 'current_production_mode', None)}")
    tcs = [u for u in units if "town_center" in (getattr(u, "type_name", "") or "")]
    tc = tcs[0].place if tcs else None
    print(f"   tc at ({tc.x},{tc.y})" if tc else "   no tc")
    for u in units:
        if getattr(u, "is_a_building", False):
            continue
        tn = getattr(u, "type_name", "") or ""
        if "villager" not in tn and tn not in ("peasant", "herdsman"):
            continue
        p = getattr(u, "place", None)
        print(f"   vil {tn} at ({p.x},{p.y})")
