"""AoE2 jl3: where do the AI's villagers actually spend their time?

Samples every simulation tick and tallies, per AI, the order state of
every worker (gather mode, building, idle).  Also records the distance
from the farm to the town center so the walking overhead is visible.
"""
from __future__ import annotations

import collections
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
MINUTES = float(sys.argv[2]) if len(sys.argv) > 2 else 8
SEED = int(sys.argv[3]) if len(sys.argv) > 3 else 42
MAP = ROOT / "mods" / "aoe2" / "multi" / MAPNAME


class _StubInterface:
    def queue_srv_event(self, *args, **kwargs):
        pass

    def __getattr__(self, name):
        return lambda *a, **k: None


world = World([], SEED)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * 1000)
world._build_map()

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

tally = [collections.Counter() for _ in comps]
samples = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    samples[0] += 1
    for ci, c in enumerate(comps):
        for u in getattr(c, "units", ()) or ():
            if getattr(u, "is_a_building", False):
                continue
            if "villager" not in (getattr(u, "type_name", "") or "") and (
                getattr(u, "type_name", "") != "peasant"
            ):
                continue
            orders = getattr(u, "orders", None) or ()
            if not orders:
                tally[ci]["idle"] += 1
                continue
            o = orders[0]
            kw = getattr(o, "keyword", "?")
            mode = getattr(o, "mode", None)
            if kw == "gather":
                idx = c._target_resource_index(getattr(o, "target", None))
                res_name = {0: "gold", 1: "wood", 2: "food"}.get(idx, "other")
                tally[ci][f"gather_{res_name}_{mode}"] += 1
            else:
                tally[ci][kw] += 1

total_ticks = samples[0]
print(f"map={MAPNAME} seed={SEED} minutes={MINUTES} ticks={total_ticks}")
for ci, c in enumerate(comps):
    print(f"--- AI{ci} {c.faction} ---")
    for name, n in tally[ci].most_common():
        print(f"   {name:>22}: {n:>7}  ({100.0*n/total_ticks:5.1f}%)")
    units = list(getattr(c, "units", ()) or ())
    tcs = [
        u for u in units if getattr(u, "type_name", "") in
        ("town_center", "briton_town_center", "frank_town_center")
    ]
    tc = tcs[0].place if tcs else None
    for u in units:
        if getattr(u, "type_name", "") != "farm":
            continue
        p = u.place
        d = (
            abs(p.x - tc.x) + abs(p.y - tc.y)
            if (p is not None and tc is not None)
            else -1
        )
        print(f"   farm at ({p.x},{p.y}) tc=({tc.x},{tc.y}) manhattan={d}")
