# -*- coding: utf-8 -*-
"""res jl1: how much gold does a mine actually yield, and how fast?"""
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

# dump deposit attrs
for d in world.objects:
    if getattr(d, "is_a_deposit", False) or d.__class__.__name__ == "Deposit":
        print("deposit", d.id, d.type_name, getattr(d, "place", None) and d.place.id,
              {k: v for k, v in vars(d).items() if "qty" in k or "resource" in k})

# count store events
from soundrts.worldorders import gathering as G

orig = G.GatherOrder._store_cargo
events = []


def patched(self):
    u = self.unit
    events.append((self.unit.place.world.time, u.id, getattr(self.unit, "cargo", None)))
    return orig(self)


G.GatherOrder._store_cargo = patched

last = 0
for i in range(int((12 * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    if world.time - last < 60000:
        continue
    last = world.time
    ev = [e for e in events if e[0] > last - 60000]
    gold_ev = [e for e in ev if e[2] and e[2][0] == "resource1"]
    print(f"t={world.time//1000}s gold={comp.resources[0]//1000} stores={len(ev)} gold_stores={len(gold_ev)}")
