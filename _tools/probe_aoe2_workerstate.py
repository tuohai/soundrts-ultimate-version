"""AoE2 jl3: per-worker gather state — target, mode, cargo, distance."""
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

last = [0]
prev_food = [None]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 60000:
        continue
    last[0] = t
    food = target.resources[2]
    delta = "" if prev_food[0] is None else f"d={round((food - prev_food[0])/1000)}"
    prev_food[0] = food
    print(f"--- t={t//1000}s res={[round(x/1000) for x in target.resources]} {delta}")
    for u in getattr(target, "_workers", ()) or ():
        orders = getattr(u, "orders", None) or ()
        if not orders:
            print(f"    W id={getattr(u,'id',None)} IDLE")
            continue
        o = orders[0]
        kw = getattr(o, "keyword", None)
        tgt = getattr(o, "target", None)
        tname = getattr(tgt, "type_name", None)
        cargo = getattr(u, "cargo", None)
        place = getattr(u, "place", None)
        tp = getattr(tgt, "place", None) if tgt is not None else None
        dist = None
        if place is not None and tp is not None:
            try:
                dist = int(place.shortest_path_distance_to(tp, target, avoid=True))
            except Exception:
                dist = "?"
        print(f"    W id={getattr(u,'id',None)} ord={kw} mode={getattr(o,'mode',None)} "
              f"tgt={tname} tgt_qty={getattr(tgt,'resource_qty',None)} "
              f"cargo={cargo} dist={dist} inside={getattr(u,'is_inside',False)}")
    for u in getattr(target, "units", ()) or ():
        if getattr(u, "type_name", "") != "farm":
            continue
        print(f"    FARM qty={getattr(u,'resource_qty',None)} cap={getattr(u,'resource_volume_max',None)} "
              f"mode={getattr(u,'current_production_mode',None)} prod={getattr(u,'is_producing',False)}")
