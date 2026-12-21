# -*- coding: utf-8 -*-
"""Trace every world.random call site (live vs spec) to find the divergence."""
import os, sys, logging, warnings, traceback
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
from soundrts.worldclient import DummyClient, Coordinator
from soundrts.game import SpectatorGame
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
JL1 = ROOT / "res" / "multi" / "jl1.txt"
config.mods = ""
res.set_mods("")
res.load_rules_and_ai()


def build(seed, with_spectator=False):
    from soundrts.lib.nofloat import PRECISION as P

    faction = rules.factions[0] if rules.factions else "human_faction"
    p1 = DummyClient("beginner")
    p1.faction = faction
    p1.alliance = "1"
    p2 = DummyClient("beginner")
    p2.faction = faction
    p2.alliance = "2"
    world = World([], seed)
    world._parse_map(JL1.read_text(encoding="utf-8"))
    world.square_width = int(world.square_width * P)
    world._build_map()
    world.populate_map([p1, p2], random_starts=False)
    if with_spectator:
        session = SimpleNamespace(
            world=world, spectator_client=None, local_client=None
        )
        spec_client = Coordinator(
            "watcher", SimpleNamespace(login="watcher", write_line=lambda s: None), session
        )
        session.spectator_client = spec_client
        session.local_client = spec_client
        SpectatorGame._create_spectator_player(session)
    return world


import random as _random

live_log = []
spec_log = []


def wrap(world, log):
    rng = world.random
    orig_choice = rng.choice
    orig_sample = rng.sample
    orig_shuffle = rng.shuffle
    orig_randint = rng.randint

    def choice(seq):
        log.append("choice")
        return orig_choice(seq)

    def sample(population, k, **kw):
        log.append("sample")
        return orig_sample(population, k, **kw)

    def shuffle(x):
        log.append("shuffle")
        return orig_shuffle(x)

    def randint(a, b):
        log.append("randint")
        return orig_randint(a, b)

    rng.choice = choice
    rng.sample = sample
    rng.shuffle = shuffle
    rng.randint = randint


live = build(42, False)
spec = build(42, True)
wrap(live, live_log)
wrap(spec, spec_log)

for i in range(int(45 * 1000 / VIRTUAL_TIME_INTERVAL)):
    live.update()
    spec.update()
    if live.random.getstate() != spec.random.getstate():
        print(f"DIVERGE at t={live.time} tick {i}")
        n = min(len(live_log), len(spec_log))
        for k in range(n):
            if live_log[k] != spec_log[k]:
                print(f"  first call #{k} differs: live={live_log[k]} spec={spec_log[k]}")
                break
        else:
            print(f"  call counts differ: live={len(live_log)} spec={len(spec_log)}")
        print("  live tail:", live_log[max(0, n - 6): n + 3])
        print("  spec tail:", spec_log[max(0, n - 6): n + 3])
        break
else:
    print("no divergence")
