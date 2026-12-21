"""AoE2 jl3: why does the intermediate AI never click feudal?

Dumps, every 60 s of game time: the AI's resources, the plan line it is on,
whether it is saving food, the unmet phase names, and what the pending
production makers are.
"""
from __future__ import annotations

import logging
import os
import sys

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
logging.disable(logging.CRITICAL)
sys.argv = [sys.argv[0]]

from soundrts import config
from soundrts.definitions import VIRTUAL_TIME_INTERVAL, rules
from soundrts.lib.nofloat import PRECISION
from soundrts.lib.resource import res

config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()

from soundrts.world import World
from soundrts.worldclient import DummyClient
from soundrts.worldplayercomputer import Computer

MAP = sys.argv[1] if len(sys.argv) > 1 else "jl3.txt"
MINUTES = float(sys.argv[2]) if len(sys.argv) > 2 else 26
SEED = int(sys.argv[3]) if len(sys.argv) > 3 else 42

text = res.text("multi/" + MAP, root=None) if False else None
from pathlib import Path

root = Path(__file__).resolve().parents[1]
p = root / "mods" / "aoe2" / "multi" / MAP

world = World([], SEED)
world._parse_map(p.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * PRECISION)
world._build_map()
p1 = DummyClient("intermediate")
p1.faction = "britons"
p1.alliance = "1"
p2 = DummyClient("intermediate")
p2.faction = "franks"
p2.alliance = "2"
world.populate_map([p1, p2], random_starts=False, equivalents=True)

comps = [
    x for x in world.players if isinstance(x, Computer) and getattr(x, "AI_type", None) == "intermediate"
]
print("PRECISION", PRECISION)
print("resource names:", rules.resource_names if hasattr(rules, "resource_names") else "?")
print("comps:", len(comps))

limit_ms = int(MINUTES * 60 * 1000)
ticks = int(limit_ms / VIRTUAL_TIME_INTERVAL)
next_report = 0
for i in range(ticks):
    world.update()
    if world.time >= next_report:
        next_report += 60 * 1000
        for c in comps:
            res_list = list(getattr(c, "resources", []) or [])
            disp = [round(x / PRECISION, 1) for x in res_list]
            try:
                plan = c._plan
                line = plan[c._line_nb] if 0 <= c._line_nb < len(plan) else "?"
                nxt = plan[c._line_nb + 1] if 0 <= c._line_nb + 1 < len(plan) else "?"
            except Exception:
                line = nxt = "?"
            try:
                phases = c._plan_unmet_phase_names()
            except Exception:
                phases = "?"
            try:
                saving = c._saving_food_for_age()
            except Exception:
                saving = "?"
            try:
                makers = list(c._pending_production_makers())
            except Exception:
                makers = "?"
            vil = len([u for u in c.units if getattr(u, "type_name", "") in ("peasant", "frank_villager")])
            buildings = sorted({getattr(u, "type_name", "?") for u in c.units if getattr(u, "is_a_building", False)})
            print(
                f"t={world.time/1000:6.0f}s {getattr(c,'faction','?'):9s} res={disp} vil={vil} "
                f"upg={list(getattr(c,'upgrades',[]) or [])}"
            )
            print(f"          line={line!r} next={nxt!r} saving={saving} phases={phases} makers={makers}")
            print(f"          buildings={buildings}")
    if any("feudal_age" in (getattr(c, "upgrades", None) or []) for c in comps):
        print("FEUDAL at", world.time / 1000, "s")
        break
