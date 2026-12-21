# -*- coding: utf-8 -*-
"""res jl1: what does the AI do after the fast discovery?"""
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


MIN = int(sys.argv[1]) if len(sys.argv) > 1 else 12
for seed in (42,):
    world, hp, comp = build(seed)
    human_start = next(
        (u.place for u in hp.units if getattr(u, "is_a_building", False)), None
    )
    last = 0
    for i in range(int((MIN * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
        world.update()
        if world.time - last >= 60000:
            last = world.time
            counts = {}
            for u in comp.units:
                counts[u.type_name] = counts.get(u.type_name, 0) + 1
            print(
                f"t={world.time//1000}s food={comp.resources[2]//1000} "
                f"wood={comp.resources[1]//1000} gold={comp.resources[0]//1000} "
                f"upg={getattr(comp,'upgrades',None)} units={counts}"
            )
    print("enemy_presence:", getattr(comp, "_enemy_presence", None))
    print("attacked_places:", getattr(comp, "_attacked_places", None))
    print("military:", [
        (u.type_name, u.place.id if u.place else None)
        for u in comp.units
        if u.type_name not in ("peasant", "townhall", "house", "mill", "farm")
    ])
