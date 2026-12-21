"""AoE2 jl3: print the filtered AI plan and the current plan line over time."""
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
    from soundrts.definitions import VIRTUAL_TIME_INTERVAL, filter_ai_executable_plan, get_ai
    from soundrts.lib.resource import res
    from soundrts.world import World
    from soundrts.worldclient import DirectClient, DummyClient
    from soundrts.worldplayercomputer import Computer
sys.argv = saved

logging.disable(logging.WARNING)
config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()

for name in ("franks_intermediate", "britons_intermediate"):
    plan = filter_ai_executable_plan(get_ai(name))
    print(f"--- {name} filtered plan ({len(plan)} lines) ---")
    for i, ln in enumerate(plan):
        print(f"  {i}: {ln}")

MAPNAME = sys.argv[1] if len(sys.argv) > 1 else "jl3.txt"
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 30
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

print()
last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 60000:
        continue
    last[0] = t
    print(f"\n=== t={t // 1000}s ===")
    for c in comps:
        plan = c._plan
        nb = c._line_nb
        line = plan[nb] if 0 <= nb < len(plan) else "?"
        r = [round(x / 1000) for x in getattr(c, "resources", ())]
        ups = set(getattr(c, "upgrades", None) or ())
        age = "F" if "feudal_age" in ups else "D"
        vil = c.nb("peasant")
        try:
            vil = c.nb(c.equivalent("peasant"))
        except Exception:
            pass
        print(
            f"  {c.faction:>8} age={age} line={nb}:{line!r} res={r} vil={vil} "
            f"keep_lj={c._keep_lumberjacks()} "
            f"wood_reserve={round(c._plan_expensive_wood_reserve(ignore_age_defer=True) / 1000)} "
            f"pending_w={c._plan_next_production_building_cost(ignore_age_defer=True)}"
        )
