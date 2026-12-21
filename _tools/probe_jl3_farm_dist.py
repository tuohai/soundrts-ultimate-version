"""AoE2 jl3: measure farm placement vs TC/mill distance and gather throughput."""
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
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 12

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

comp = [
    p
    for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
][0]


def d(a, b):
    return round(((a.x - b.x) ** 2 + (a.y - b.y) ** 2) ** 0.5, 1)


last = [0]
prev_food = [0]
prev_t = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 60000:
        continue
    dt = (t - prev_t[0]) / 1000.0
    rate = (comp.resources[2] - prev_food[0]) / dt if dt else 0
    prev_food[0] = comp.resources[2]
    prev_t[0] = t
    last[0] = t
    tc = None
    mills = []
    farms = []
    for u in getattr(comp, "units", ()) or ():
        tn = getattr(u, "type_name", "")
        if tn == "town_center" or tn == "townhall":
            tc = u
        elif "mill" in tn:
            mills.append(u)
        elif getattr(u, "auto_cultivate", 0):
            farms.append(u)
    print(
        f"t={t//1000:5d}s food={round(comp.resources[2]/1000)} rate={rate:.2f}/s "
        f"farms={len(farms)} qty={[getattr(f,'resource_qty',0) for f in farms]}"
    )
    for f in farms:
        fp = getattr(f, "place", None)
        print(
            f"    farm at {fp} dist_tc={d(fp, tc.place) if tc and fp else None} "
            f"dist_mill={[d(fp, m.place) for m in mills if fp]} "
            f"stores={getattr(f,'storable_resource_types',None)}"
        )
    for m in mills:
        mp = getattr(m, "place", None)
        print(
            f"    mill {getattr(m,'type_name','')} at {mp} "
            f"dist_tc={d(mp, tc.place) if tc and mp else None} "
            f"stores={getattr(m,'storable_resource_types',None)}"
        )
    # where do the food gatherers go?
    for w in comp._workers:
        o = comp._worker_gather_order(w)
        if o is None:
            continue
        tgt = getattr(o, "target", None)
        if getattr(tgt, "auto_cultivate", 0):
            wp = getattr(w, "place", None)
            tp = getattr(tgt, "place", None)
            cargo = getattr(w, "cargo", None)
            print(
                f"    farmer at {wp} target_farm={tp} dist={d(wp, tp) if wp and tp else None} "
                f"mode={getattr(o,'mode',None)} cargo={cargo}"
            )
