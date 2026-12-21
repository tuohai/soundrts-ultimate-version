# -*- coding: utf-8 -*-
"""res jl1: instrument _send_workers_toward_resources decisions."""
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


from soundrts.worldplayercomputer import Computer

orig = Computer._send_workers_toward_resources


def patched(self, resource_indices, max_workers=None):
    if resource_indices:
        n_w = max(1, len(getattr(self, "_workers", ()) or ()))
        counts = {}
        for u in getattr(self, "_workers", ()) or ():
            idx = self._worker_gather_resource_index(u)
            if idx is not None:
                counts[idx] = counts.get(idx, 0) + 1
        print(
            f"  t={self.world.time//1000}s send idx={list(resource_indices)} "
            f"counts={counts} n_w={n_w} "
            f"wood_cap={self._wood_gather_worker_cap(n_w)} "
            f"gold_need={self._plan_unit_gold_need()} "
            f"gold={self.resources[0]//1000} wood={self.resources[1]//1000} "
            f"keep_lumb={self._keep_lumberjacks()} "
            f"gold_needed={self._gold_is_needed()}"
        )
    return orig(self, resource_indices, max_workers=max_workers)


Computer._send_workers_toward_resources = patched

seed = int(sys.argv[1]) if len(sys.argv) > 1 else 42
world, hp, comp = build(seed)
last = 0
for i in range(int((12 * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    if world.time - last >= 30000:
        last = world.time
