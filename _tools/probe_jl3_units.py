# -*- coding: utf-8 -*-
"""jl3: list all AI0 owned units (type_name) over time."""
from __future__ import annotations

import logging
import os
import sys
import warnings
from collections import Counter
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

logging.getLogger().setLevel(logging.CRITICAL)
for _n in ("warning", "info", "debug", "error"):
    setattr(logging, _n, lambda *a, **k: None)

saved = sys.argv
sys.argv = [sys.argv[0]]
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    from soundrts import config

    config.debug_mode = 0
    config.mods = "aoe2"
    from soundrts.lib.resource import res

    res.set_mods("aoe2")
    res.load_rules_and_ai()
    from soundrts.lib.nofloat import PRECISION
    from soundrts.world import World
    from soundrts.worldclient import DirectClient, DummyClient
    from soundrts.worldplayercomputer import Computer

sys.argv = saved

MAP = ROOT / "mods" / "aoe2" / "multi" / "jl3.txt"


class _StubInterface:
    def queue_srv_event(self, *a, **k):
        pass

    def __getattr__(self, n):
        return lambda *a, **k: None


world = World([], 42)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * PRECISION)
world._build_map()
human = DirectClient("idle_human", None)
human.faction = "britons"
human.alliance = "1"
human.interface = _StubInterface()
clients = [human]
for i, fac in enumerate(["franks", "chinese", "mongols"]):
    c = DummyClient("intermediate")
    c.faction = fac
    c.alliance = str(i + 2)
    clients.append(c)
world.populate_map(clients, random_starts=False, equivalents=True)

comps = [
    p
    for p in world.players
    if isinstance(p, Computer) and getattr(p.client, "AI_type", None) == "intermediate"
]
TARGET = comps[0]


def fmt(ms):
    s = ms / 1000.0
    return f"{int(s // 60)}m{s % 60:04.1f}s"


last = -1
while world.time < 8 * 60 * 1000:
    world.update()
    if world.time - last < 30 * 1000:
        continue
    last = world.time
    res_list = list(getattr(TARGET, "resources", []) or [])
    wood = res_list[1] if len(res_list) > 1 else 0
    food = res_list[2] if len(res_list) > 2 else 0
    cnt = Counter()
    detail = []
    for u in getattr(TARGET, "units", ()) or ():
        tn = getattr(getattr(u, "type", None), "type_name", None) or getattr(
            u, "type_name", None
        )
        is_site = getattr(u, "type_name", None) == "buildingsite"
        cnt[(tn, is_site)] += 1
        if tn and "farm" in str(tn):
            detail.append(
                (
                    getattr(u, "id", None),
                    tn,
                    is_site,
                    getattr(u, "resource_qty", "NA"),
                    getattr(u, "hp", None),
                    getattr(u, "hp_max", None),
                )
            )
    # gather targets that are farms
    gtargets = Counter()
    for u in getattr(TARGET, "_workers", ()) or ():
        orders = getattr(u, "orders", None) or ()
        if orders and getattr(orders[0], "keyword", None) == "gather":
            tgt = getattr(orders[0], "target", None)
            tn = getattr(getattr(tgt, "type", None), "type_name", None) or getattr(
                tgt, "type_name", None
            )
            owner = getattr(getattr(tgt, "player", None), "id", None)
            gtargets[(tn, owner)] += 1
    print(
        f"=== t={fmt(world.time)} wood={int(wood/1000)} food={int(food/1000)} "
        f"counts={dict(cnt)}"
    )
    print(f"    farm-detail={detail}")
    print(f"    gather-targets={dict(gtargets)}")
    sys.stdout.flush()
