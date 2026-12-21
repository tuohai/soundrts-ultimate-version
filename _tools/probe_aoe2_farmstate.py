"""AoE2 jl3: farm / food-engine state timeline for the intermediate AIs.

Prints, every 30 s of game time and for every intermediate AI:
  * the current plan line and the unmet phases
  * the resources (food / wood / gold)
  * every farm: its resource_qty and current_production_mode
  * whether the AI still considers "keep farms producing"
  * how many villagers are ordered to a farm vs. a wild food deposit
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

print(f"map={MAPNAME} seed={SEED} minutes={MINUTES} comps={len(comps)}")

last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 30000:
        continue
    last[0] = t
    print(f"\n--- t={t // 1000}s ---")
    for c in comps:
        try:
            plan_line = c._plan[c._line_nb] if 0 <= c._line_nb < len(c._plan) else "?"
        except Exception:
            plan_line = "?"
        r = getattr(c, "resources", ()) or ()
        farms = []
        for u in getattr(c, "units", ()) or ():
            if getattr(u, "type_name", "") != "farm":
                continue
            farms.append(
                (
                    int(getattr(u, "resource_qty", 0) or 0),
                    getattr(u, "current_production_mode", None),
                    bool(getattr(u, "is_producing", False)),
                    bool(getattr(u, "orders", None)),
                )
            )
        # count villagers by what they are gathering
        on_farm = on_food_dep = on_other = 0
        hist = {}
        for u in getattr(c, "units", ()) or ():
            if getattr(u, "is_a_building", False):
                continue
            tn = getattr(u, "type_name", "?")
            hist[tn] = hist.get(tn, 0) + 1
            if not hasattr(u, "orders") or not u.orders:
                continue
            order = u.orders[0]
            tgt = getattr(order, "target", None)
            ttn = getattr(tgt, "type_name", None)
            if ttn == "farm":
                on_farm += 1
            elif ttn in ("orchard", "food_carcass", "food_livestock"):
                on_food_dep += 1
            else:
                on_other += 1
        try:
            keep = c._should_keep_farms_producing()
        except Exception as e:
            keep = f"ERR:{e}"
        try:
            phases = c._plan_unmet_phase_names(lookahead=True)
        except Exception:
            phases = ()
        try:
            saving = c._saving_food_for_age()
        except Exception:
            saving = "?"
        try:
            gathered = c.stats.get("gathered", 2)
        except Exception:
            gathered = -1
        try:
            consumed = c.consumed_resources()[2]
        except Exception:
            consumed = -1
        print(
            f"  {getattr(c, 'faction', '?'):>8} line={c._line_nb}:{plan_line!r} "
            f"res(f/w/g)={[round(x / 1000) for x in r[:3]]} "
            f"unmet={list(phases)} saving={saving} keep_farms={keep} "
            f"food_gathered={gathered / 1000:.1f} food_spent={consumed / 1000:.1f}"
        )
        print(
            f"           farms={farms} workers: farm={on_farm} wildfood={on_food_dep} other={on_other} units={hist}"
        )
