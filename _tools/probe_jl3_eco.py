"""AoE2 jl3: probe the intermediate AI's economy state (workers, farms, orders)."""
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

MAP = ROOT / "mods" / "aoe2" / "multi" / "jl3.txt"
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 14

world = World([], 42)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * 1000)
world._build_map()


class _StubInterface:
    def queue_srv_event(self, *a, **k):
        pass

    def __getattr__(self, name):
        return lambda *a, **k: None


human = DirectClient("idle_human", None)
human.faction = "britons"
human.alliance = "1"
human.interface = _StubInterface()
clients = [human]
for faction, alliance in [("franks", "2")]:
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
comp = comps[0]

last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 60000:
        continue
    last[0] = t
    res_ = [round(x / 1000) for x in getattr(comp, "resources", ()) or ()][:3]
    villagers = [
        u
        for u in getattr(comp, "units", ()) or ()
        if getattr(u, "type_name", "") in ("peasant", "villager")
    ]
    military = [
        u
        for u in getattr(comp, "units", ()) or ()
        if getattr(u, "is_a_building", False)
        or getattr(u, "type_name", "") in ("peasant", "villager")
        or getattr(u, "type_name", "").startswith("aoe_")
        is False
    ]
    army = {}
    for u in getattr(comp, "units", ()) or ():
        tn = getattr(u, "type_name", "")
        if tn in ("peasant", "villager"):
            continue
        if getattr(u, "is_a_building", False):
            continue
        army[tn] = army.get(tn, 0) + 1
    farms = [
        u for u in getattr(comp, "units", ()) or () if getattr(u, "type_name", "") == "farm"
    ]
    buildings = [
        u
        for u in getattr(comp, "units", ()) or ()
        if getattr(u, "is_a_building", False)
    ]
    btypes = {}
    for b in buildings:
        btypes[b.type_name] = btypes.get(b.type_name, 0) + 1
    # Where are the villagers working?
    gather = {}
    for v in villagers:
        o = getattr(v, "current_order", None)
        key = getattr(o, "keyword", None) or type(o).__name__
        gather[key] = gather.get(key, 0) + 1
    print(
        f"t={t//1000:5d}s res={res_} villagers={len(villagers)} "
        f"farms={len(farms)} "
        f"farm_qty={[getattr(f,'resource_qty',0) for f in farms]} "
        f"army={army} buildings={btypes}"
    )
    gather = {}
    for v in villagers:
        o = getattr(v, "current_order", None)
        key = getattr(o, "keyword", None) or type(o).__name__
        gather[key] = gather.get(key, 0) + 1
    print(f"        villager_orders={gather}")
    print(
        "        wood_cap=%s keep_lumberjacks=%s cultivate_missing_wood=%s "
        "food_engine=%s reserve=%s"
        % (
            comp._wood_gather_worker_cap(len(villagers)),
            comp._keep_lumberjacks(),
            comp._cultivate_missing_wood(),
            comp._food_engine_running(),
            comp._plan_expensive_wood_reserve(ignore_age_defer=True),
        )
    )
