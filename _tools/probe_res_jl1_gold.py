# -*- coding: utf-8 -*-
"""res jl1: why is the gold stockpile stuck at 2?"""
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

print("=== resource types ===")
for name in ("resource1", "resource2", "resource3"):
    try:
        print(name, rules.resource_types.get(name) if hasattr(rules, "resource_types") else "?")
    except Exception as e:
        print(name, "err", e)
for n in dir(rules):
    if "resource" in n.lower():
        print("attr:", n)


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
MIN = int(sys.argv[2]) if len(sys.argv) > 2 else 10
world, hp, comp = build(seed)
print("=== deposits known to AI ===")
for d in comp.perception:
    if hasattr(d, "resource_type"):
        print(" deposit", d.id, d.type_name, getattr(d, "resource_type", None), d.place.id if d.place else None, "qty", getattr(d, "resource_qty", None))
last = 0
for i in range(int((MIN * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    if world.time - last >= 60000:
        last = world.time
        print(f"--- t={world.time//1000}s gold={comp.resources[0]//1000} wood={comp.resources[1]//1000} food={comp.resources[2]//1000} line={comp.get_line_nb()}")
        for u in comp._workers:
            orders = getattr(u, "orders", None) or ()
            if not orders:
                print(f"   {u.id} idle at {u.place.id if u.place else None}")
                continue
            o = orders[0]
            t = getattr(o, "target", None)
            print(f"   {u.id} {o.keyword}/{getattr(o,'mode',None)} tgt={getattr(t,'type_name',None)}"
                  f" rt={getattr(t,'resource_type',None)} place={getattr(t,'place',None) and t.place.id}"
                  f" uplace={u.place.id if u.place else None} cargo={getattr(u,'cargo',None)}")
