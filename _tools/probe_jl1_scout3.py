# -*- coding: utf-8 -*-
"""Probe: res jl1 — why the scout disappears and returns late (seed 42 vs 46)."""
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


for seed in (42, 46):
    world, hp, comp = build(seed)
    print(f"===== seed {seed}")
    last = 0
    disc = None
    for i in range(int((6 * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
        world.update()
        if disc is None:
            for o in comp.perception:
                if getattr(o, "player", None) is hp:
                    disc = world.time
        if world.time - last >= 6000:
            last = world.time
            rows = []
            for u in comp.units:
                orders = getattr(u, "orders", None) or ()
                kw = getattr(orders[0], "keyword", None) if orders else None
                tgt = getattr(orders[0], "target", None) if orders else None
                rows.append(
                    f"u{u.id}:{getattr(u,'type_name','?')}@{u.place.id if u.place else None}"
                    f"[{kw}->{getattr(tgt,'id',None)}]"
                )
            print(f"t={world.time//1000}s {rows}")
        if disc is not None and world.time > 240000:
            break
