# -*- coding: utf-8 -*-
"""res jl1: which resource is each worker on, and where does gold income go?"""
import os, sys, logging, warnings, collections
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.argv = [sys.argv[0]]
warnings.simplefilter("ignore")
logging.disable(logging.WARNING)
from soundrts import config
from soundrts.definitions import VIRTUAL_TIME_INTERVAL, rules
from soundrts.lib.resource import res
from soundrts.world import World
from soundrts.worldclient import DirectClient, DummyClient
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JL1 = ROOT / "res" / "multi" / "jl1.txt"
config.mods = ""
res.set_mods("")
res.load_rules_and_ai()

faction = rules.factions[0] if rules.factions else "human_faction"
world = World([], int(sys.argv[1]) if len(sys.argv) > 1 else 42)
world._parse_map(JL1.read_text(encoding="utf-8"))
from soundrts.lib.nofloat import PRECISION as P
world.square_width = int(world.square_width * P)
world._build_map()


class _Stub:
    def queue_srv_event(self, *a, **k):
        pass
    def __getattr__(self, name):
        return lambda *a, **k: None


human = DirectClient("idle_human", None)
human.faction = faction
human.alliance = "1"
human.interface = _Stub()
cpu = DummyClient("intermediate")
cpu.faction = faction
cpu.alliance = "2"
world.populate_map([human, cpu], random_starts=False)
comp = list(world.players)[1]


def worker_res(u):
    idx = comp._worker_gather_resource_index(u)
    if idx is not None:
        return {0: "G", 1: "W", 2: "F"}.get(idx, "?")
    orders = getattr(u, "orders", None) or ()
    if orders:
        return "o:" + (getattr(orders[0], "keyword", "?") or "?")
    return "idle"


last = 0
for i in range(int((14 * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    if world.time - last >= 30000:
        last = world.time
        ws = [w for w in comp.units if getattr(w, "type_name", "") == "peasant"]
        alloc = collections.Counter(worker_res(w) for w in ws)
        print(
            f"t={world.time//1000}s line={comp.get_line_nb()} "
            f"gold={comp.resources[0]//1000} wood={comp.resources[1]//1000} "
            f"w={len(ws)} {dict(alloc)} "
            f"capw={comp._wood_gather_worker_cap(len(ws))} "
            f"goldneed={comp._plan_unit_gold_need()} "
            f"barracks={comp.nb('barracks')} footman={comp.nb('footman')} "
            f"peasant={comp.nb('peasant')}"
        )
