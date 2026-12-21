# -*- coding: utf-8 -*-
"""res jl1: trace the scout's life and the gold pass decisions."""
import os, sys, logging, warnings, collections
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
world = World([], int(sys.argv[1]) if len(sys.argv) > 1 else 42)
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

prev_scout = None
last = 0
for i in range(int((14 * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    # scout state
    scouts = [u for u in comp.units if getattr(u, "_is_scout", False)]
    cur = scouts[0] if scouts else None
    if cur is not prev_scout:
        if prev_scout is not None:
            print(f"t={world.time//1000}s scout gone (was {prev_scout.type_name})")
        if cur is not None:
            print(f"t={world.time//1000}s scout = {cur.type_name} id={cur.id}")
        prev_scout = cur
    if world.time - last >= 30000:
        last = world.time
        print(
            f"t={world.time//1000}s line={comp.get_line_nb()} "
            f"gold={comp.resources[0]//1000} wood={comp.resources[1]//1000} "
            f"workers={comp.nb('peasant')} "
            f"enemy_presence={len(comp._enemy_presence)} "
            f"perception_enemies={len([o for o in comp.perception if getattr(o,'player',None) is human])}"
        )
