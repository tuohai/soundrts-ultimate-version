# -*- coding: utf-8 -*-
"""jl3: full AI timeline - economy, age-ups, army, attacks."""
from __future__ import annotations

import logging
import os
import sys
import warnings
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

EVENTS = []
SOLDIER_TYPES = {
    "militia",
    "spearman",
    "aoe_archer",
    "skirmisher",
    "scout_cavalry",
    "aoe_knight",
    "throwing_axeman",
    "chu_ko_nu",
    "chinese_villager",
    "mangudai",
}


def fmt(ms):
    s = ms / 1000.0
    return f"{int(s // 60)}m{s % 60:04.1f}s"


prev_upgrades = {}
prev_army = {}
attack_times = {}

last = -1
while world.time < 25 * 60 * 1000:
    world.update()
    if world.time - last < 30 * 1000:
        continue
    last = world.time
    for c in comps:
        tag = c.client.faction
        res_list = list(getattr(c, "resources", []) or [])
        wood = res_list[1] if len(res_list) > 1 else 0
        food = res_list[2] if len(res_list) > 2 else 0
        ups = tuple(getattr(c, "upgrades", None) or ())
        army = [
            u
            for u in (getattr(c, "units", ()) or ())
            if getattr(u, "type_name", None) in SOLDIER_TYPES
        ]
        farms = [
            u
            for u in (getattr(c, "units", ()) or ())
            if getattr(u, "auto_cultivate", 0)
        ]
        blds = sorted(
            {
                getattr(getattr(u, "type", None), "type_name", None)
                for u in (getattr(c, "units", ()) or ())
                if getattr(u, "is_a_building", False)
                and getattr(getattr(u, "type", None), "type_name", None)
            }
        )
        old_ups = prev_upgrades.get(tag, ())
        new_ups = [u for u in ups if u not in old_ups]
        if new_ups:
            EVENTS.append((world.time, tag, "upgrade", ",".join(new_ups)))
        prev_upgrades[tag] = ups
        old_army = prev_army.get(tag, 0)
        if len(army) > old_army:
            EVENTS.append(
                (world.time, tag, "army", f"{old_army}->{len(army)}")
            )
        prev_army[tag] = len(army)
        if tag == "franks":
            print(
                f"t={fmt(world.time)} wood={int(wood/1000)} food={int(food/1000)} "
                f"farms={len(farms)} qty={[getattr(f,'resource_qty',0) for f in farms]} "
                f"army={len(army)} up={list(ups)}"
            )
    sys.stdout.flush()

print("\n=== EVENTS ===")
for t, tag, kind, detail in EVENTS:
    print(f"{fmt(t):>9} {tag:<9} {kind:<8} {detail}")
