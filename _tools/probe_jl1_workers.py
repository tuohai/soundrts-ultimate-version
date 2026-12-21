# -*- coding: utf-8 -*-
"""jl1 探针：统计 AI 工人分配（采集食物/木头/建造）。"""
from pathlib import Path
import os
import sys

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from soundrts import config

config.mods = "aoe2"

from soundrts.lib.resource import res

res.set_mods("aoe2")
res.load_rules_and_ai()

from soundrts.definitions import VIRTUAL_TIME_INTERVAL, rules
from soundrts.lib.nofloat import PRECISION
from soundrts.world import World
from soundrts.worldclient import DummyClient
from soundrts.worldplayercomputer import Computer

MAP = ROOT / "mods" / "aoe2" / "multi" / "jl1.txt"

world = World([], 42)
world._parse_map(MAP.read_text(encoding="utf-8"))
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
    p
    for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]
brit = [c for c in comps if c.faction == "britons"][0]


def worker_states(c):
    out = {"food": 0, "wood": 0, "gold": 0, "idle": 0, "build": 0, "other": 0}
    detail = []
    for w in c._workers:
        o = getattr(w, "orders", None) or ()
        kw = getattr(o[0], "keyword", None) if o else None
        tgt = getattr(o[0], "target", None) if o else None
        rt = getattr(tgt, "resource_type", None) if tgt is not None else None
        tn = getattr(tgt, "type_name", None) if tgt is not None else None
        detail.append((kw, rt, tn))
        if kw == "gather":
            if rt == "resource3":
                out["food"] += 1
            elif rt == "resource2":
                out["wood"] += 1
            elif rt == "resource1":
                out["gold"] += 1
            else:
                out["other"] += 1
        elif kw in ("build", "buildsite"):
            out["build"] += 1
        elif kw is None:
            out["idle"] += 1
        else:
            out["other"] += 1
    return out, detail


LIMIT = 8 * 60 * 1000
ticks = int(LIMIT / VIRTUAL_TIME_INTERVAL)
next_log = 0
for i in range(ticks):
    world.update()
    t = world.time
    if t >= next_log:
        next_log += 40 * 1000
        farms = sum(1 for u in brit.units if u.type_name == "farm")
        st, detail = worker_states(brit)
        print(
            f"t={t/1000:4.0f}s farms={farms} food={brit.resources[2]//PRECISION:4d} "
            f"wood={brit.resources[1]//PRECISION:4d} {st}"
        )
        if int(t // 1000) % 80 == 0:
            for d in detail:
                print(f"      {d}")
    if "feudal_age" in brit.upgrades:
        break
