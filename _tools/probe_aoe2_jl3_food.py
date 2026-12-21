"""AoE2 jl3: minute-by-minute food/wood state for the two intermediate AIs."""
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
    from soundrts.worldclient import DummyClient
    from soundrts.worldplayercomputer import Computer
sys.argv = saved

logging.disable(logging.WARNING)
config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()

MAP = ROOT / "mods" / "aoe2" / "multi" / (sys.argv[1] if len(sys.argv) > 1 else "jl3.txt")


def describe(u):
    orders = getattr(u, "orders", None) or ()
    if not orders:
        return "idle"
    o = orders[0]
    kw = getattr(o, "keyword", "?")
    tgt = getattr(o, "target", None)
    tn = getattr(tgt, "type_name", None)
    return f"{kw}:{tn}"


world = World([], 42)
world._parse_map(MAP.read_text(encoding="utf-8"))
from soundrts.lib.nofloat import PRECISION as P

world.square_width = int(world.square_width * P)
world._build_map()
p1 = DummyClient("intermediate")
p1.faction = "britons"
p1.alliance = "1"
p2 = DummyClient("intermediate")
p2.faction = "franks"
p2.alliance = "2"
world.populate_map([p1, p2], random_starts=False, equivalents=True)

comps = [
    p
    for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]

last = -1
for _ in range(int((16 * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t // 30000 != last:
        last = t // 30000
        for c in comps:
            peasants = [
                u
                for u in c.units
                if getattr(u, "type_name", "") in ("peasant", "frank_villager", "briton_villager")
            ]
            tasks = Counter(describe(u) for u in peasants)
            farms = [
                u
                for u in c.units
                if getattr(u, "type_name", "") in ("farm", "briton_farm", "frank_farm")
            ]
            blds = [
                getattr(u, "type_name", "?")
                for u in c.units
                if getattr(u, "is_a_building", False)
            ]
            print(
                f"t={t:>7} {getattr(c, 'faction', '?'):>9} "
                f"line={getattr(c, '_line_nb', '?'):>2} "
                f"res={[int(x) for x in c.resources]} "
                f"upg={list(getattr(c, 'upgrades', ()))} "
                f"v={len(peasants)} {dict(tasks)} "
                f"farms={[(f.resource_qty, getattr(f, 'is_producing', None)) for f in farms]} "
                f"bld={blds}"
            )
