"""res jl1: instrument the gold/wood ping-pong inside one send call."""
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

orig_send = Computer._send_workers_toward_resources
state = {"n": 0}


def send(self, resource_indices, max_workers=None):
    state["n"] += 1
    if state["n"] == 5:
        n_w = len(self._workers)
        print(f"--- send #{state['n']} t={self.world.time//1000}s indices={resource_indices} n_w={n_w}")
        print(f"    wood_cap={self._wood_gather_worker_cap(n_w)}")
        print(f"    keep_lumberjacks={self._keep_lumberjacks()}")
        print(f"    reserve={self._plan_expensive_wood_reserve(ignore_age_defer=True)}")
        print(f"    plan_unit_gold_need={self._plan_unit_gold_need()}")
        print(f"    age_missing={self._age_up_missing_resource_types()}")
        print(f"    res={list(self.resources)}")
        for w in self._workers:
            o = self._worker_gather_order(w)
            tgt = getattr(o, "target", None) if o else None
            print(
                f"    w target={getattr(tgt,'type_name',None)} "
                f"idx={self._worker_gather_resource_index(w)} "
                f"cargo={getattr(w,'cargo',None)} "
                f"carrying={self._worker_is_carrying(w)}"
            )
    return orig_send(self, resource_indices, max_workers)


Computer._send_workers_toward_resources = send

for _ in range(int((60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()

print("final", list(comp.resources))
for w in comp._workers:
    o = comp._worker_gather_order(w)
    tgt = getattr(o, "target", None) if o else None
    print("   w target", getattr(tgt, "type_name", None))
