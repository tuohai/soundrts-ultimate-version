# -*- coding: utf-8 -*-
"""res jl1: fine gold cycle, 5s sampling, 60s window."""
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
START = int(sys.argv[2]) if len(sys.argv) > 2 else 560
END = int(sys.argv[3]) if len(sys.argv) > 3 else 620
world, hp, comp = build(seed)
nextprint = START * 1000
while world.time < END * 1000:
    world.update()
    if world.time >= nextprint:
        nextprint += 5000
        info = []
        for u in comp._workers:
            orders = getattr(u, "orders", None) or ()
            if not orders:
                info.append(f"{u.id}:idle@{u.place.id if u.place else None}")
                continue
            o = orders[0]
            t = getattr(o, "target", None)
            info.append(
                f"{u.id}:{o.keyword}/{getattr(o,'mode',None)}->"
                f"{getattr(t,'type_name',None)}@{getattr(t,'place',None) and t.place.id}"
                f" u@{u.place.id if u.place else None} cargo={getattr(u,'cargo',None)}"
            )
        print(f"t={world.time//1000}s gold={comp.resources[0]//1000} | " + " | ".join(info))
