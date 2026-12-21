# -*- coding: utf-8 -*-
"""Prototype: keep a dedicated scout (economy pass must not steal it).

Usage: python _tools/probe_jl1_scout6.py
"""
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
from soundrts.worldplayercomputer import Computer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JL1 = ROOT / "res" / "multi" / "jl1.txt"

config.mods = ""
res.set_mods("")
res.load_rules_and_ai()


def _is_explorer(u):
    orders = getattr(u, "orders", None) or ()
    return bool(orders) and getattr(orders[0], "keyword", None) == "auto_explore"


_orig_send = Computer._send_workers_toward_resources
_orig_idle = Computer._idle_workers_gather


def patched_send(self, resource_indices, max_workers=None):
    workers = getattr(self, "_workers", None)
    if not workers:
        return _orig_send(self, resource_indices, max_workers)
    hidden = [u for u in workers if _is_explorer(u)]
    for u in hidden:
        workers.remove(u)
    try:
        return _orig_send(self, resource_indices, max_workers)
    finally:
        for u in hidden:
            if u not in workers:
                workers.append(u)


def patched_idle(self):
    workers = getattr(self, "_workers", None)
    if not workers:
        return _orig_idle(self)
    hidden = [u for u in workers if _is_explorer(u)]
    for u in hidden:
        workers.remove(u)
    try:
        return _orig_idle(self)
    finally:
        for u in hidden:
            if u not in workers:
                workers.append(u)


Computer._send_workers_toward_resources = patched_send
Computer._idle_workers_gather = patched_idle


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


disc_list = []
for seed in (42, 43, 44, 45, 46):
    world, hp, comp = build(seed)
    disc = None
    for i in range(int((10 * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
        world.update()
        if disc is None:
            for o in comp.perception:
                if getattr(o, "player", None) is hp:
                    disc = world.time
                    break
        if disc is not None:
            break
    disc_list.append(disc)
    print(f"seed {seed} disc={disc}")
print("spread:", max(disc_list) - min(disc_list), disc_list)
