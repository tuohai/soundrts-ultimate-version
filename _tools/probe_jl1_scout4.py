# -*- coding: utf-8 -*-
"""Prototype: deterministic explore target selection + dedicated scout.

Usage: python _tools/probe_jl1_scout4.py [deterministic|random] [protect]
"""
import os, sys, logging, warnings
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.argv = [sys.argv[0]]
warnings.simplefilter("ignore")
logging.disable(logging.WARNING)

MODE = sys.argv[1] if len(sys.argv) > 1 else "deterministic"
PROTECT = "protect" in sys.argv

from soundrts import config
from soundrts.definitions import VIRTUAL_TIME_INTERVAL, rules
from soundrts.lib.resource import res
from soundrts.world import World
from soundrts.worldclient import DirectClient, DummyClient
from soundrts.worldunit.worldcreature import Creature
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JL1 = ROOT / "res" / "multi" / "jl1.txt"

config.mods = ""
res.set_mods("")
res.load_rules_and_ai()

_orig_pick = Creature._pick_unknown_squares


def det_pick(self, max_n: int = 10):
    player = self.player
    observed = getattr(player, "strictly_observed_before_squares", None)
    if observed is None:
        return _orig_pick(self, max_n)
    squares = player.world.squares
    unknown = [s for s in squares if s not in observed]
    if not unknown:
        return []
    return unknown[:max_n]


if MODE == "deterministic":
    Creature._pick_unknown_squares = det_pick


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


if PROTECT:
    from soundrts.worldplayercomputer import Computer

    _orig_send = Computer._send_workers_toward_resources

    def patched(self, resource_indices, max_workers=None):
        protected = getattr(self, "_protected_scout", None)
        if protected is not None and protected.is_alive:
            workers = getattr(self, "_workers", None)
            if workers is not None:
                try:
                    workers.remove(protected)
                except ValueError:
                    pass
        try:
            return _orig_send(self, resource_indices, max_workers)
        finally:
            if protected is not None and protected.is_alive:
                workers = getattr(self, "_workers", None)
                if workers is not None and protected not in workers:
                    workers.insert(0, protected)

    Computer._send_workers_toward_resources = patched

    _orig_explorer = Computer._send_explorer

    def patched_explorer(self):
        # Remember which unit is the scout so the gather pass leaves it alone.
        cands = self.best_explorers()
        if cands:
            self._protected_scout = cands[0]
        return _orig_explorer(self)

    Computer._send_explorer = patched_explorer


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
