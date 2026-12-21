"""res jl1: trace AI perception growth to find what causes discovery jitter."""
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
print(JL1.read_text(encoding="utf-8")[:1500])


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
    hp_start = next((u.place for u in hp.units if getattr(u, "is_a_building", False)), None)
    print("   human start:", getattr(hp_start, "id", None))
    ai_start = next((u.place for u in comp.units if getattr(u, "is_a_building", False)), None)
    print("   ai start:", getattr(ai_start, "id", None))
    last = 0
    for _ in range(int((6 * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
        world.update()
        t = world.time
        if t - last < 20000:
            continue
        last = t
        units = []
        for u in comp.units:
            if getattr(u, "is_a_building", False):
                continue
            units.append((getattr(u, "type_name", "?"),
                          getattr(getattr(u, "place", None), "id", None),
                          getattr(u.orders[0], "keyword", None) if u.orders else None))
        n_hp = sum(1 for o in comp.perception if getattr(o, "player", None) is hp)
        print(f"   t={t//1000:5d}s human_seen={n_hp} units={units}")
