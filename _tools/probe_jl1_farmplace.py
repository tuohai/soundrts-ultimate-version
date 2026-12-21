"""AoE2 jl1: why is the farm placed 1 square away from the mill?"""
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
    from soundrts import worldplayercomputer_sc_build as scb

sys.argv = saved

logging.disable(logging.WARNING)
config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()

MAP = ROOT / "mods" / "aoe2" / "multi" / (sys.argv[2] if len(sys.argv) > 2 else "jl1.txt")
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 12

world = World([], 42)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * 1000)
world._build_map()

clients = []
for faction, alliance in [("britons", "1"), ("franks", "2")]:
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

_orig_choose = scb.choose_build_target


def choose(ai, building_type, starting_place=None, resource_type=None):
    name = getattr(building_type, "type_name", None) or getattr(
        building_type, "__name__", None
    )
    res_ = _orig_choose(ai, building_type, starting_place, resource_type)
    if name == "farm" and ai in comps:
        print(f"[{ai.faction}] choose_build_target(farm) start={starting_place} -> {res_}")
        cands = scb._meadow_candidates(ai, starting_place, resource_type)
        for m in cands[:12]:
            try:
                d = starting_place.shortest_path_distance_to(m.place, ai, avoid=True)
            except Exception:
                d = "?"
            valid = scb.build_site_valid(ai, building_type, m.place, m.x, m.y)
            print(
                f"    meadow#{getattr(m,'id','?')} place={m.place} dist={d} valid={valid} "
                f"perc={m in ai.perception} mem={m in (ai.memory or ())}"
            )
    return res_


scb.choose_build_target = choose
import soundrts.worldplayercomputer as wpc

wpc.choose_build_target = choose

for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()

print("=== final meadows on the TC square ===")
for c in comps:
    tc = None
    for u in c.units:
        if getattr(u, "type_name", None) in ("town_center", "townhall"):
            tc = u
    if tc is None:
        continue
    print(f"--- {c.faction} tc={tc.place}")
    for o in getattr(tc.place, "objects", ()) or ():
        print(f"    obj {getattr(o, 'type_name', '?')}#{getattr(o, 'id', '?')} {o}")
