"""res jl1: compare worker distribution HEAD vs current (why no food at all)."""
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

orig_send = Computer._send_workers_toward_resources
calls = []


def send(self, resource_indices, max_workers=None):
    calls.append((self.world.time // 1000, list(resource_indices), max_workers))
    return orig_send(self, resource_indices, max_workers)


Computer._send_workers_toward_resources = send

last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 120000:
        continue
    last[0] = t
    workers = list(getattr(comp, "_workers", ()) or ())
    tasks = {}
    for w in workers:
        orders = getattr(w, "orders", None) or ()
        o = orders[0] if orders else None
        kw = getattr(o, "keyword", None) if o else "idle"
        tgt = getattr(o, "target", None) if o else None
        key = (kw, getattr(tgt, "type_name", None) or getattr(tgt, "resource_type", None))
        tasks[key] = tasks.get(key, 0) + 1
    print(
        f"t={t//1000:5d}s res={[round(x/1000) for x in comp.resources[:3]]} "
        f"workers={len(workers)} tasks={tasks} line={getattr(comp,'_line_nb',None)}"
    )
    print(f"        recent_sends={calls[-6:]}")
    print(
        f"        keep_lumberjacks={comp._keep_lumberjacks()} "
        f"wood_cap={comp._wood_gather_worker_cap(len(workers))} "
        f"age_up_needs_food={comp._age_up_needs_food()} "
        f"missing_types={comp._age_up_missing_resource_types()} "
        f"plan_unit_gold={comp._plan_unit_gold_need()}"
    )
