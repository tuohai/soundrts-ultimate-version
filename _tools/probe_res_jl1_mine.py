# -*- coding: utf-8 -*-
"""res jl1: gold mine depletion + income accounting."""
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
prev_gold = comp.resources[0]
last = 0
for i in range(int((12 * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    if world.time - last < 30000:
        continue
    last = world.time
    g = comp.resources[0]
    mines = []
    for d in comp.perception.union(comp.memory):
        if getattr(d, "resource_type", None) == "resource1":
            mines.append((d.id, d.place.id, getattr(d, "resource_qty", None)))
    n_gold = sum(
        1
        for u in comp._workers
        for o in (getattr(u, "orders", None) or ())
        if o.keyword == "gather" and getattr(o.target, "resource_type", None) == "resource1"
    )
    n_wood = sum(
        1
        for u in comp._workers
        for o in (getattr(u, "orders", None) or ())
        if o.keyword == "gather" and getattr(o.target, "resource_type", None) == "resource2"
    )
    print(
        f"t={world.time//1000}s gold={g//1000} (+{(g-prev_gold)//1000}/30s) "
        f"workers={len(comp._workers)} on_gold={n_gold} on_wood={n_wood} "
        f"mines={mines} line={comp.get_line_nb()}"
    )
    prev_gold = g
