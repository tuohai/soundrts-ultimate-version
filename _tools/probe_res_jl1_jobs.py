# -*- coding: utf-8 -*-
"""res jl1: worker job assignment + plan line over time."""
import os, sys, logging, warnings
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


def build(seed):
    faction = rules.factions[0] if rules.factions else "human_faction"
    world = World([], seed)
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
    pl = list(world.players)
    return world, pl[0], pl[1]


seed = int(sys.argv[1]) if len(sys.argv) > 1 else 42
MIN = int(sys.argv[2]) if len(sys.argv) > 2 else 12
world, hp, comp = build(seed)
last = 0
for i in range(int((MIN * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    if world.time - last >= 30000:
        last = world.time
        jobs = []
        for u in comp._workers:
            orders = getattr(u, "orders", None) or ()
            kw = getattr(orders[0], "keyword", None) if orders else None
            tgt = getattr(orders[0], "target", None) if orders else None
            rt = getattr(tgt, "resource_type", None) or getattr(tgt, "type_name", None)
            jobs.append(f"{u.id}:{kw}/{rt}")
        print(
            f"t={world.time//1000}s line={comp.get_line_nb()} "
            f"gold={comp.resources[0]//1000} wood={comp.resources[1]//1000} "
            f"food={comp.resources[2]//1000} jobs={jobs}"
        )
