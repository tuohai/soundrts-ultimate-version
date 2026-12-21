"""res jl1: track the exploring peasant's trajectory for two seeds."""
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
    from soundrts.worldclient import DirectClient, DummyClient

sys.argv = saved

logging.disable(logging.WARNING)
config.mods = ""
res.set_mods("")
res.load_rules_and_ai()

JL1 = ROOT / "res" / "multi" / "jl1.txt"


def build(seed):
    faction = rules.factions[0] if rules.factions else "human_faction"
    world = World([], seed)
    world._parse_map(JL1.read_text(encoding="utf-8"))
    world.square_width = int(world.square_width * 1000)
    world._build_map()

    class _StubInterface:
        def queue_srv_event(self, *a, **k):
            pass

        def __getattr__(self, name):
            return lambda *a, **k: None

    human = DirectClient("idle_human", None)
    human.faction = faction
    human.alliance = "1"
    human.interface = _StubInterface()
    cpu = DummyClient("intermediate")
    cpu.faction = faction
    cpu.alliance = "2"
    world.populate_map([human, cpu], random_starts=False)
    players = list(world.players)
    return world, players[0], players[1]


for seed in (42, 46):
    world, hp, comp = build(seed)
    print(f"=== seed {seed}")
    last = 0
    for _ in range(int((4 * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
        world.update()
        t = world.time
        if t - last < 4000:
            continue
        last = t
        info = []
        for u in comp.units:
            if getattr(u, "is_a_building", False):
                continue
            kw = getattr(u.orders[0], "keyword", None) if u.orders else None
            if kw != "auto_explore":
                continue
            dest = getattr(u, "_destination", None)
            info.append((getattr(u, "place", None).id,
                         getattr(dest, "id", None)))
        hp_seen = sum(1 for o in comp.perception if getattr(o, "player", None) is hp)
        print(f"   t={t//1000:5d}s explorers={info} human_seen={hp_seen} "
              f"plan_line={getattr(comp,'_line_nb',None)}")
