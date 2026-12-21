"""AoE2 jl3: trace farm build attempts in detail."""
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

orig_ensure = Computer._ensure_resource_buildings
last_print = [0]


def ensure(self, missing_indices):
    out = orig_ensure(self, missing_indices)
    if self.world.time - last_print[0] < 20000:
        return out
    last_print[0] = self.world.time
    farms = [
        u for u in getattr(self, "units", ()) or ()
        if getattr(u, "auto_cultivate", 0)
    ]
    print(
        f"  ensure t={self.world.time//1000}s missing={missing_indices} "
        f"farms={len(farms)} target={self._target_resource_building_count(2)} "
        f"wood={self.resources[1]} food={self.resources[2]} "
        f"low_thr_food={self._resource_low_threshold(2)} "
        f"age_up_needs_food={self._age_up_needs_food()} "
        f"saving_food={self._saving_food_for_age()} "
        f"age_missing={self._age_up_missing_resource_types()}"
    )
    return out


Computer._ensure_resource_buildings = ensure

last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 60000:
        continue
    last[0] = t
    farms = [
        u for u in getattr(comp, "units", ()) or ()
        if getattr(u, "auto_cultivate", 0)
    ]
    print(
        f"== t={t//1000}s res={[round(x/1000) for x in comp.resources[:3]]} "
        f"farms={len(farms)} farm_qty={[getattr(f,'resource_qty',0) for f in farms]} "
        f"workers={len(comp._workers)} line={getattr(comp,'_line_nb',None)} "
        f"upgrades={list(getattr(comp,'upgrades',[]) or [])}"
    )
