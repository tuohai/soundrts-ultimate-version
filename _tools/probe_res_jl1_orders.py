"""res jl1: log every take_order the AI issues to its workers."""
from __future__ import annotations

import logging
import os
import sys
import warnings
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

saved = sys.argv
sys.argv = [saved[0] if saved else "probe"]
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    from soundrts import config
    from soundrts.definitions import VIRTUAL_TIME_INTERVAL, rules
    from soundrts.lib.resource import res
    from soundrts.world import World
    from soundrts.worldclient import DummyClient
    from soundrts.worldplayercomputer import Computer

    sys.argv = saved

logging.disable(logging.WARNING)
config.mods = ""
res.set_mods("")
res.load_rules_and_ai()

MAP = ROOT / "res" / "multi" / "jl1.txt"
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 2

world = World([], 42)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * 1000)
world._build_map()

faction = rules.factions[0] if rules.factions else "human_faction"
human = DummyClient("timers")
human.faction = faction
human.alliance = "1"
cpu = DummyClient("beginner")
cpu.faction = faction
cpu.alliance = "2"
world.populate_map([human, cpu], random_starts=False)

comp = [
    p
    for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "beginner"
][0]

from soundrts.worldunit.worldcreature import Creature

orig_take = Creature.take_order
log = []


def take(self, order, *a, **k):
    if getattr(self, "player", None) is comp:
        log.append((self.world.time // 1000, list(order)))
    return orig_take(self, order, *a, **k)


Creature.take_order = take

for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()

print("total orders:", len(log))
for entry in log[:60]:
    print("   ", entry)
