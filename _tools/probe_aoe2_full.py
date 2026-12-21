"""AoE2 jl3: comprehensive economy probe.

Tracks per AI: resources, buildings, workers by *actual* gather resource
(using the AI's own _target_resource_index on every order), farm state, and
the wood/food reserve decisions.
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
    from soundrts.worldclient import DirectClient, DummyClient
    from soundrts.worldplayercomputer import Computer

sys.argv = saved

logging.disable(logging.WARNING)
config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()

MAPNAME = sys.argv[1] if len(sys.argv) > 1 else "jl3.txt"
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 12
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

GATHER_KWS = ("gather", "go_gather", "bring_back", "store")


def worker_job(ai, u):
    """Classify a worker by the resource it is actually working on."""
    for o in getattr(u, "orders", None) or ():
        kw = getattr(o, "keyword", None)
        if kw in GATHER_KWS:
            tgt = getattr(o, "target", None)
            idx = ai._target_resource_index(tgt)
            if idx is not None:
                return idx
            tn = getattr(tgt, "type_name", None)
            if tn:
                return tn
            return "?"
        if kw:
            return kw
    return "idle"


last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 60000:
        continue
    last[0] = t
    for c in comps:
        jobs = {}
        for u in getattr(c, "_workers", ()) or ():
            j = worker_job(c, u)
            jobs[j] = jobs.get(j, 0) + 1
        blds = sorted(
            getattr(u, "type_name", "?")
            for u in getattr(c, "units", ()) or ()
            if getattr(u, "is_a_building", False)
        )
        farms = [
            f"q{getattr(u,'resource_qty',0)//1000}/{getattr(u,'current_production_mode',None)}"
            for u in getattr(c, "units", ()) or ()
            if getattr(u, "type_name", "") == "farm"
        ]
        soldiers = sum(
            1
            for u in getattr(c, "units", ()) or ()
            if not getattr(u, "is_a_building", False)
            and getattr(u, "type_name", "") not in
            ("peasant", "sheep", "wolf", "boar", "deer")
            and "villager" not in getattr(u, "type_name", "")
            and "herdsman" not in getattr(u, "type_name", "")
        )
        print(
            f"t={t//1000:>5}s {getattr(c,'faction','?'):>8} "
            f"res={[round(x/1000) for x in c.resources]} "
            f"line={c._line_nb} "
            f"jobs={jobs} "
            f"farms={farms} "
            f"blds={blds} "
            f"sold={soldiers} "
            f"cultW={c._cultivate_missing_wood()//1000} "
            f"resv={c._plan_expensive_wood_reserve(ignore_age_defer=True)//1000} "
            f"keepLJ={c._keep_lumberjacks()} "
            f"woodcap={c._wood_gather_worker_cap(len(getattr(c,'_workers',()) or ()))} "
            f"keepF={c._should_keep_farms_producing()}"
        )
    print()
