"""AoE2 jl3: food-economy accounting for the intermediate AIs.

Prints, every 10 s, for each computer AI:
  * food in the bank, and the food income over the last interval
  * how many workers are on food / wood / other, and their walk distance
  * how far the farms are from the town center (travel time is the suspect:
    a farm at the far end of the base means most of the gather cycle is
    spent walking, not harvesting).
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
MINUTES = float(sys.argv[2]) if len(sys.argv) > 2 else 10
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

prev_food = {}
last_t = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last_t[0] < 10000:
        continue
    dt = (t - last_t[0]) / 1000.0
    last_t[0] = t
    print(f"===== t={t // 1000}s =====")
    for ci, c in enumerate(comps):
        units = list(getattr(c, "units", ()) or ())
        farms = [u for u in units if getattr(u, "type_name", "") == "farm"]
        tcs = [
            u
            for u in units
            if getattr(u, "type_name", "")
            in ("town_center", "briton_town_center", "frank_town_center")
        ]
        tc = tcs[0].place if tcs else None
        food = c.resources[2] // 1000 if len(c.resources) > 2 else 0
        prev = prev_food.get(ci)
        income = "-" if prev is None else f"+{food - prev}/min"
        prev_food[ci] = food
        onfood = onwood = onother = 0
        dsum = 0
        dn = 0
        for u in units:
            if getattr(u, "is_a_building", False):
                continue
            orders = getattr(u, "orders", None) or ()
            if not orders or orders[0].keyword != "gather":
                continue
            tgt = orders[0].target
            idx = c._target_resource_index(tgt)
            if idx == 2:
                onfood += 1
                tp = getattr(tgt, "place", None)
                if tp is not None and u.place is not None:
                    dsum += abs(tp.x - u.place.x) + abs(tp.y - u.place.y)
                    dn += 1
            elif idx == 1:
                onwood += 1
            else:
                onother += 1
        fsum = sum(
            abs(f.place.x - tc.x) + abs(f.place.y - tc.y)
            for f in farms
            if f.place is not None and tc is not None
        )
        army = [
            u.type_name
            for u in units
            if not getattr(u, "is_a_building", False)
            and u.type_name
            not in ("peasant", "sheep", "scout_cavalry", "wolf", "boar", "deer")
            and "villager" not in u.type_name
            and "herdsman" not in u.type_name
        ]
        print(
            f"  AI{ci} {c.faction:>8} food={food:>4} {income:>10}"
            f" res={c.resources[0]//1000},{c.resources[1]//1000},{c.resources[2]//1000}"
            f" w(food/wood/other)={onfood}/{onwood}/{onother}"
            f" farms={len(farms)} fq={[f.resource_qty for f in farms]}"
            f" farm_tc_dist={fsum}"
            f" worker_farm_dist={dsum // dn if dn else 0}"
            f" army={len(army)} line={c._line_nb}"
            f" plan={c._plan[c._line_nb] if c._plan else ''!r}"
        )
