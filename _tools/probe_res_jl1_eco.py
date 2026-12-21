"""res jl1: worker economy probe — how many peasants, what are they doing."""
from __future__ import annotations

import logging
import os
import sys
import warnings
from collections import Counter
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
    from soundrts.definitions import VIRTUAL_TIME_INTERVAL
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
    from soundrts.definitions import rules
    from soundrts.lib.nofloat import PRECISION as P

    faction = rules.factions[0] if rules.factions else "human_faction"
    world = World([], seed)
    world._parse_map(JL1.read_text(encoding="utf-8"))
    world.square_width = int(world.square_width * P)
    world._build_map()

    class _Stub:
        def queue_srv_event(self, *a, **k):
            pass

        def __getattr__(self, n):
            return lambda *a, **k: None

    human = DirectClient("idle_human", None)
    human.faction = faction
    human.alliance = "1"
    human.interface = _Stub()
    cpu = DummyClient("intermediate")
    cpu.faction = faction
    cpu.alliance = "2"
    world.populate_map([human, cpu], random_starts=False)
    players = list(world.players)
    return world, players[0], players[1]


seed = int(sys.argv[1]) if len(sys.argv) > 1 else 42
world, hp, comp = build(seed)
last = -1
for _ in range(int((11 * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t // 60000 != last:
        last = t // 60000
        peasants = [
            u for u in comp.units if getattr(u, "type_name", "") == "peasant"
        ]
        tasks = Counter()
        for p in peasants:
            tasks[str(getattr(p, "task", "?"))] += 1
        farms = [
            u for u in comp.units
            if getattr(u, "type_name", "") == "farm"
        ]
        farmvol = [getattr(f, "resource_volume", "?") for f in farms]
        soldiers = Counter(
            getattr(u, "type_name", "?")
            for u in comp.units
            if not getattr(u, "is_a_building", False)
            and getattr(u, "type_name", "") != "peasant"
        )
        print(
            f"t={t:>7} line={getattr(comp, '_line_nb', '?'):>2} "
            f"res={[int(x) for x in comp.resources]} "
            f"peas={len(peasants)} tasks={dict(tasks)} "
            f"farms={len(farms)} vol={farmvol} army={dict(soldiers)}"
        )
