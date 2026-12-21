"""AoE2 jl3: why is a specific farm not recultivating?

Prints, for every farm of every intermediate AI, the exact reason the
recultivation does not happen:
  keep_farms / steal_wood / can_afford / producing / orders / qty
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
    p
    for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]
print(f"map={MAPNAME} seed={SEED} minutes={MINUTES} comps={len(comps)}")


def d(x):
    return round(x / 1000) if isinstance(x, (int, float)) else x


last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 60000:
        continue
    last[0] = t
    for c in comps:
        farms = [
            u
            for u in getattr(c, "units", ()) or ()
            if getattr(u, "type_name", "") == "farm"
        ]
        if not farms:
            continue
        keep = c._should_keep_farms_producing()
        print(f"--- t={t // 1000}s {getattr(c, 'faction', '?')} line={c._line_nb} "
              f"res={[d(x) for x in c.resources[:3]]} keep_farms={keep} "
              f"on_wood={c._count_gatherers_for_resource(1)} "
              f"workers={len(getattr(c, '_workers', ()) or ())}")
        for u in farms:
            prod = getattr(u, "production_cost", None)
            if prod is None:
                prod = getattr(getattr(u, "type", None), "production_cost", None)
            steal = c._would_spend_past_plan_building(prod, ignore_age_defer=True)
            afford = c._can_afford_production_cost(u)
            print(f"    farm qty={d(getattr(u, 'resource_qty', 0))} "
                  f"mode={getattr(u, 'current_production_mode', None)!r} "
                  f"prod={prod} producing={getattr(u, 'is_producing', False)} "
                  f"orders={len(getattr(u, 'orders', ()) or ())} "
                  f"steal={steal} afford={afford}")
