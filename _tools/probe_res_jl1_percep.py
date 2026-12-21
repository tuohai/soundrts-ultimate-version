# -*- coding: utf-8 -*-
"""res jl1: is the human peasant visible to the AI before the scout dies?"""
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

faction = rules.factions[0] if rules.factions else "human_faction"
world = World([], 42)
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

for i in range(int((60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t % 2000:
        continue
    sc = [u for u in comp.units if getattr(u, "_is_scout", False)]
    s = sc[0] if sc else None
    print(
        f"t={t//1000}s scout={s.place.id if s else None} "
        f"percep_enemy={[ (o.type_name, o.place.id) for o in comp.perception if getattr(o,'player',None) is human ]} "
        f"mem_enemy={[ (o.type_name, o.place.id) for o in comp.memory if getattr(o,'player',None) is human ]} "
        f"enemy_presence={[p.id for p in comp._enemy_presence]} "
        f"enemy_menace={[(p.id,v) for p,v in comp._enemy_menace.items()]}"
    )
