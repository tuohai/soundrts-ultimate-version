"""AoE2 jl3: decisive probe — farms (qty/mode) + workers by real resource index."""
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
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 8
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
    p
    for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]
target = comps[-1]

_orig_send = Computer._send_workers_toward_resources
calls = Counter() if False else {}


def send(self, resource_indices, max_workers=None):
    if self is target:
        key = tuple(resource_indices)
        calls[key] = calls.get(key, 0) + 1
    return _orig_send(self, resource_indices, max_workers)


Computer._send_workers_toward_resources = send

last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 30000:
        continue
    last[0] = t
    counts = {0: 0, 1: 0, 2: 0, "none": 0}
    for u in getattr(target, "_workers", ()) or ():
        idx = "none"
        for o in getattr(u, "orders", None) or ():
            if getattr(o, "keyword", None) == "gather":
                idx = target._target_resource_index(o.target)
                if idx is None:
                    idx = "none"
                break
        counts[idx] = counts.get(idx, 0) + 1
    farms = []
    for u in getattr(target, "units", ()) or ():
        if getattr(u, "type_name", "") != "farm":
            continue
        farms.append(
            f"qty={getattr(u,'resource_qty',0)//1000} mode={getattr(u,'current_production_mode',None)} "
            f"prod={getattr(u,'is_producing',False)} ord={len(getattr(u,'orders',()) or ())}"
        )
    print(
        f"t={t//1000:>5}s res={[round(x/1000) for x in target.resources]} "
        f"line={target._line_nb} "
        f"w/gold={counts.get(0,0)} w/wood={counts.get(1,0)} w/food={counts.get(2,0)} "
        f"w/none={counts.get('none',0)} "
        f"farms({len(farms)})={farms} "
        f"cultWood={target._cultivate_missing_wood()//1000} "
        f"reserve={target._plan_expensive_wood_reserve(ignore_age_defer=True)//1000} "
        f"woodcap={target._wood_gather_worker_cap(len(getattr(target,'_workers',()) or ()))} "
        f"keepLJ={target._keep_lumberjacks()} "
        f"calls={dict(calls)}"
    )
    for u in getattr(target, "units", ()) or ():
        if getattr(u, "type_name", "") != "farm":
            continue
        print(f"      FARMDBG auto_cult={getattr(u,'auto_cultivate',0)!r} "
              f"is_producing={getattr(u,'is_producing',False)!r} "
              f"orders={getattr(u,'orders',None)!r} "
              f"qty={getattr(u,'resource_qty',None)!r} "
              f"pcost={getattr(u,'production_cost','MISSING')!r}")
