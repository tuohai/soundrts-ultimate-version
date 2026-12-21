"""res jl1: trace Computer.gather calls and the wood/gold worker passes."""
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
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 8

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

orig_gather = Computer.gather
orig_send = Computer._send_workers_toward_resources


def gather(self, cost, population):
    missing = self.missing_resources(cost)
    print(
        f"  gather cost={cost} missing={missing} res={list(self.resources)} "
        f"plan_wood_bldg={self._plan_wood_building_cost(ignore_age_defer=True)} "
        f"farm_replant={self._farm_recultivate_wood()} "
        f"food_bldg_wood={self._food_building_wood_need()} "
        f"keep_lumberjacks={self._keep_lumberjacks()} "
        f"wood_cap={self._wood_gather_worker_cap(len(self._workers))}"
    )
    return orig_gather(self, cost, population)


def send(self, resource_indices, max_workers=None):
    print(f"    send({resource_indices}, max_workers={max_workers})")
    return orig_send(self, resource_indices, max_workers)


Computer.gather = gather
Computer._send_workers_toward_resources = send

for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()

print()
print("final res", list(comp.resources), "workers", len(comp._workers))
