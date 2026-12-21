# -*- coding: utf-8 -*-
"""AoE2 jl3: why does no wood gather pass ever run?

Shows the plan, the current line, the pending production makers and the
wood reserve that gates the wood gather pass.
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
    from soundrts.worldclient import DummyClient
    from soundrts.worldplayercomputer import Computer
sys.argv = saved

logging.disable(logging.WARNING)
config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()

MAPNAME = sys.argv[1] if len(sys.argv) > 1 else "jl3.txt"
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 8
SEED = int(sys.argv[3]) if len(sys.argv) > 3 else 42
WHICH = int(sys.argv[4]) if len(sys.argv) > 4 else 0
MAP = ROOT / "mods" / "aoe2" / "multi" / MAPNAME

world = World([], SEED)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * 1000)
world._build_map()

p1 = DummyClient("intermediate")
p1.faction = "britons"
p1.alliance = "1"
p2 = DummyClient("intermediate")
p2.faction = "franks"
p2.alliance = "2"
world.populate_map([p1, p2], random_starts=False, equivalents=True)

comps = [
    x for x in world.players
    if isinstance(x, Computer) and getattr(x, "AI_type", None) == "intermediate"
]
c = comps[WHICH]
print("faction:", getattr(c, "faction", "?"))
print("PLAN:")
for i, ln in enumerate(getattr(c, "_plan", ()) or ()):
    print(f"  {i}: {ln}")

last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 60000:
        continue
    last[0] = t
    line = getattr(c, "_line_nb", None)
    plan = getattr(c, "_plan", ()) or ()
    cur = plan[line] if isinstance(line, int) and line < len(plan) else None
    makers = []
    for mc in c._pending_production_makers(ignore_age_defer=True):
        makers.append(
            (
                getattr(mc, "type_name", None) or getattr(mc, "__name__", None),
                list(getattr(mc, "cost", ()) or ()),
            )
        )
    print(
        f"t={t//1000}s line={line} cur={cur!r} "
        f"res={[round(x/1000) for x in c.resources[:3]]} "
        f"reserve={c._plan_expensive_wood_reserve(ignore_age_defer=True)//1000} "
        f"farm_w={c._age_up_farm_wood_reserve()//1000} "
        f"before_first={c._before_first_expensive_food_age()} "
        f"makers={makers}"
    )
