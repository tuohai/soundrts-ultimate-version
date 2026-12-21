"""AoE2 jl3: trace every farm decision (replant / steal_wood / mode).

Answers: does the empty farm ever get its 60 wood back, and if not, why?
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

# Instrument the farm decisions.
events = []
orig_idle = Computer._idle_resource_buildings_produce


def idle(self):
    for u in getattr(self, "units", ()) or ():
        if getattr(u, "type_name", "") != "farm":
            continue
        before = (
            getattr(u, "resource_qty", 0),
            getattr(u, "current_production_mode", None),
            getattr(u, "is_producing", False),
        )
        needs = self._farm_needs_recultivate(u)
        steal = False
        if needs:
            prod = getattr(u, "production_cost", None) or ()
            steal = self._would_spend_past_plan_building(prod, ignore_age_defer=True)
        events.append(
            (
                self.world.time,
                before,
                needs,
                steal,
                self.resources[1] if len(self.resources) > 1 else 0,
                getattr(u, "is_producing", False),
                list(getattr(u, "orders", ()) or ()),
            )
        )
    return orig_idle(self)


Computer._idle_resource_buildings_produce = idle

last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 60000:
        continue
    last[0] = t
    farms = [
        (
            getattr(u, "resource_qty", 0) // 1000,
            getattr(u, "current_production_mode", None),
            getattr(u, "is_producing", False),
        )
        for u in getattr(comp, "units", ()) or ()
        if getattr(u, "type_name", "") == "farm"
    ]
    res_ = [round(x / 1000) for x in getattr(comp, "resources", ()) or ()][:3]
    print(f"t={t//1000:5d}s res={res_} farms(qty,mode,prod)={farms}")

print()
print("=== farm decision trace (last 40 distinct) ===")
seen = set()
for ev in events[-40:]:
    print(
        f"t={ev[0]//1000:5d}s qty_raw={ev[1][0]} mode={ev[1][1]} "
        f"prod={ev[1][2]} needs_replant={ev[2]} steal_wood={ev[3]} wood={ev[4]//1000} "
        f"is_producing={ev[5]} orders={[(getattr(o,'keyword',None)) for o in ev[6]]}"
    )
