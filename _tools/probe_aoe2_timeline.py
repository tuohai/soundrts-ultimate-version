"""AoE2 jl3: 30-second timeline per AI: plan line, workers per order, resources."""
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
    from soundrts.definitions import VIRTUAL_TIME_INTERVAL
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
MINUTES = float(sys.argv[2]) if len(sys.argv) > 2 else 15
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

prev = {}


def snap(c):
    units = list(getattr(c, "units", ()) or ())
    vils = 0
    kinds = collections.Counter()
    for u in units:
        if getattr(u, "is_a_building", False):
            continue
        tn = getattr(u, "type_name", "") or ""
        if "villager" not in tn and tn not in ("peasant", "herdsman"):
            continue
        vils += 1
        orders = getattr(u, "orders", None) or ()
        if not orders:
            kinds["idle"] += 1
            continue
        o = orders[0]
        kw = getattr(o, "keyword", "?")
        if kw == "gather":
            idx = c._target_resource_index(getattr(o, "target", None))
            rn = {0: "gold", 1: "wood", 2: "food"}.get(idx, "other")
            kinds[f"g_{rn}"] += 1
        elif kw == "build":
            kinds["build"] += 1
        elif kw == "repair":
            kinds["repair"] += 1
        else:
            kinds[kw] += 1
    return vils, kinds


for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t % 30000:
        continue
    print(f"===== t={t // 1000}s =====")
    for ci, c in enumerate(comps):
        vils, kinds = snap(c)
        food = c.resources[2] // 1000
        wood = c.resources[1] // 1000
        gold = c.resources[0] // 1000
        p = prev.get(ci)
        inc = "" if p is None else f" dfood={food - p:+d}"
        prev[ci] = food
        units = list(getattr(c, "units", ()) or ())
        farms = sum(1 for u in units if getattr(u, "type_name", "") == "farm")
        sites = sum(
            1
            for u in units
            if getattr(u, "is_a_building", False)
            and getattr(u, "hp", 0) < getattr(u, "hp_max", 0)
        )
        sol = [
            getattr(u, "type_name", "")
            for u in units
            if not getattr(u, "is_a_building", False)
            and getattr(u, "type_name", "") not in
            ("peasant", "sheep", "wolf", "boar", "deer", "scout_cavalry")
            and "villager" not in (getattr(u, "type_name", "") or "")
            and "herdsman" not in (getattr(u, "type_name", "") or "")
        ]
        line = c._plan[c._line_nb] if c._plan else ""
        print(
            f"  AI{ci} {c.faction:>8} L{c._line_nb} {line!r:<22}"
            f" res={gold},{wood},{food}{inc}"
            f" vils={vils} farms={farms} sites={sites} sol={len(sol)}"
            f" | {dict(kinds)}"
        )
