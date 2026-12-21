# -*- coding: utf-8 -*-
"""res jl1: what happens to the scout unit 93?"""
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
world, hp, comp = build(seed)
for i in range(int((2 * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    u = world.objects.get("93")
    if u is None:
        print(f"t={world.time//1000}s unit 93 GONE")
        break
    if world.time % 3000 == 0:
        print(
            f"t={world.time//1000}s u93 hp={getattr(u,'hp',None)} "
            f"place={u.place.id if u.place else None} "
            f"inside={getattr(u,'is_inside',None)} "
            f"orders={[getattr(o,'keyword',None) for o in (getattr(u,'orders',None) or ())]} "
            f"inunits={u in comp.units}"
        )
print("human units:", [(u.id, u.type_name, u.hp) for u in hp.units])
print("comp units:", [(u.id, u.type_name, u.hp) for u in comp.units])
