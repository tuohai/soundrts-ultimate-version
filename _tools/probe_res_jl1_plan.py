# -*- coding: utf-8 -*-
"""res jl1: what plan lines does the AI actually have, and which one is active?"""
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
print("AI type:", getattr(comp, "ai_type", None), "brain:", getattr(comp, "_ai_brain", None))
for i, l in enumerate(comp._plan):
    print(i, repr(l))
print("line_nb", comp.get_line_nb())

last = 0
for i in range(int((12 * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    if world.time - last >= 60000:
        last = world.time
        print(
            f"t={world.time//1000}s line={comp.get_line_nb()} "
            f"goal={getattr(comp,'_utility_goal',None)} "
            f"gold={comp.resources[0]//1000} wood={comp.resources[1]//1000} food={comp.resources[2]//1000} "
            f"upg={getattr(comp,'upgrades',None)} "
            f"units={sorted(set(u.type_name for u in comp.units))} "
            f"nb_footman={comp.nb('footman')}"
        )
print("final line", comp.get_line_nb(), repr(comp._plan[comp.get_line_nb()]))
