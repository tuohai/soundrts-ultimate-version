"""jl3: why does an AI with thousands of food never click Feudal?

Prints the plan line, the current-line unit types, the unmet phase names
per type, the pending upgrades (phase units) and the raw resources.
"""
from __future__ import annotations

import os
import sys
import warnings
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

saved = sys.argv
sys.argv = [saved[0] if saved else "probe"]
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    from soundrts import config
    from soundrts.definitions import VIRTUAL_TIME_INTERVAL
    from soundrts.lib.nofloat import PRECISION as P
    from soundrts.lib.resource import res
    from soundrts.world import World
    from soundrts.worldclient import DummyClient
    from soundrts.worldplayercomputer import Computer
    from soundrts.worldunit import Worker
sys.argv = saved

config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()

MAP = ROOT / "mods" / "aoe2" / "multi" / "jl3.txt"
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 22
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 42
FACS = ["britons", "franks", "chinese", "mongols"]

world = World([], SEED)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * P)
world._build_map()
clients = []
for i, fac in enumerate(FACS, start=1):
    c = DummyClient("intermediate")
    c.faction = fac
    c.alliance = str(i)
    clients.append(c)
world.populate_map(clients, random_starts=False, equivalents=True)
comps = [
    p
    for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]
last_min = -1
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    minute = world.time // 60000
    if minute == last_min or minute < 16:
        continue
    last_min = minute
    for c in comps:
        if c.faction not in ("britons", "mongols"):
            continue
        try:
            line = c._plan[c._line_nb]
        except Exception:
            line = "?"
        try:
            types = list(c._iter_current_get_line_types())
        except Exception as exc:
            types = [f"ERR {exc}"]
        unmet = {}
        for t in types:
            try:
                unmet[t] = list(c._unmet_phase_names_for_type(t))
            except Exception as exc:
                unmet[t] = [f"ERR {exc}"]
        upg = [
            (getattr(u, "name", getattr(u, "type_name", "?")),
             getattr(u, "type_name", "?"))
            for u in (getattr(c, "upgrades", None) or ())
        ]
        vils = sum(1 for u in c.units if isinstance(u, Worker))
        print(
            f"m{minute:>3} {c.faction:9} res={list(c.resources)} v={vils} "
            f"line_nb={getattr(c, '_line_nb', '?')} line={line!r}"
        )
        print(f"      types={types}")
        print(f"      unmet={unmet}")
        print(f"      upgrades={upg}")
        print(
            "      should_click=",
            c._should_click_plan_phase(),
            "click_phase_names=",
            list(c._plan_unmet_phase_names(lookahead=True)),
        )
