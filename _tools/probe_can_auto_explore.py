# -*- coding: utf-8 -*-
"""Check can_auto_explore on real unit instances + res mod workers."""
import os
import sys
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from soundrts import config

from soundrts.lib.resource import res


def build_world(map_path):
    from soundrts.lib.nofloat import PRECISION
    from soundrts.world import World
    from soundrts.worldclient import DummyClient

    world = World([], 42)
    world._parse_map(Path(map_path).read_text(encoding="utf-8"))
    world.square_width = int(world.square_width * PRECISION)
    world._build_map()
    p1 = DummyClient("intermediate")
    p1.faction = "britons"
    p1.alliance = "1"
    p2 = DummyClient("intermediate")
    p2.faction = "franks"
    p2.alliance = "2"
    world.populate_map([p1, p2], random_starts=False, equivalents=True)
    return world


for mod, maprel in (("aoe2", "mods/aoe2/multi/jl1.txt"), ("res", "res/multi/jl1.txt")):
    config.mods = mod
    res.set_mods(mod)
    res.load_rules_and_ai()
    from soundrts.definitions import rules
    from soundrts.worldplayercomputer import Computer
    from soundrts.worldunit import Soldier

    print(f"===== {mod} =====")
    workers = [
        n
        for n in rules.classnames()
        if rules.get(n, "class") == ["worker"]
    ]
    print(f"  worker classes: {workers}")
    m = ROOT / maprel
    if not m.is_file():
        print(f"  map {maprel} missing")
        continue
    world = build_world(m)
    comps = [
        p
        for p in world.players
        if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
    ]
    for c in comps[:1]:
        for u in c.units:
            print(
                f"  {getattr(u, 'type_name', '?'):20s} speed={getattr(u, 'speed', 0):5d} "
                f"soldier={isinstance(u, Soldier)} "
                f"can_auto_explore={getattr(u, 'can_auto_explore', 'MISSING')}"
            )
        from soundrts.worldplayercomputer import value_as_an_explorer

        for u in c.units:
            if getattr(u, "speed", 0) > 0:
                print(
                    f"    key {getattr(u, 'type_name', '?'):18s} "
                    f"{value_as_an_explorer(u)[0]}"
                )
