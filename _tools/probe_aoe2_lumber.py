"""AoE2 jl3: lumberjack efficiency probe.

For every worker on wood: its target deposit, the distance to that deposit,
the distance to the drop-off (mill/lumbermill/TC), and its cargo state.
The dark-age wood income must pay for the 60-wood farm recultivations.
"""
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
    from soundrts.worldplayercomputer import Computer
sys.argv = saved

logging.disable(logging.WARNING)
config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()

MAPNAME = sys.argv[1] if len(sys.argv) > 1 else "jl3.txt"
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 12
SEED = int(sys.argv[3]) if len(sys.argv) > 3 else 42
MAP = ROOT / "mods" / "aoe2" / "multi" / MAPNAME

world = World([], SEED)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * 1000)
world._build_map()


class _StubInterface:
    def queue_srv_event(self, *args, **kwargs):
        pass

    def __getattr__(self, name):
        return lambda *a, **k: None


human = DirectClient("idle_human", None)
human.faction = "britons"
human.alliance = "1"
human.interface = _StubInterface()
clients = [human]
for faction, alliance in [("franks", "2"), ("britons", "3"), ("franks", "4")]:
    c = DummyClient("intermediate")
    c.faction = faction
    c.alliance = alliance
    clients.append(c)
world.populate_map(clients, random_starts=False, equivalents=True)

comps = [
    p for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]
SW = world.square_width


def sqdist(a, b):
    if a is None or b is None:
        return -1
    return int(((a.x - b.x) ** 2 + (a.y - b.y) ** 2) ** 0.5) // SW


last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 120000:
        continue
    last[0] = t
    for c in comps:
        woods = [
            u for u in getattr(c, "units", ()) or ()
            if getattr(u, "type_name", "") in ("lumbermill", "frank_lumbermill")
        ]
        tcs = [
            u for u in getattr(c, "units", ()) or ()
            if getattr(u, "type_name", "") == "town_center"
        ]
        drops = woods + tcs
        lines = []
        for u in getattr(c, "_workers", ()) or ():
            orders = getattr(u, "orders", None) or ()
            o = orders[0] if orders else None
            if getattr(o, "keyword", None) != "gather":
                continue
            tgt = getattr(o, "target", None)
            tidx = c._target_resource_index(tgt)
            mode = getattr(o, "mode", None)
            cargo = getattr(u, "cargo", None)
            cq = 0
            if isinstance(cargo, tuple) and len(cargo) == 2:
                cq = int(cargo[1] or 0) // 1000
            if tidx != 1:
                continue
            tq = getattr(tgt, "qty", None)
            if tq is None:
                tq = getattr(tgt, "resource_qty", None)
            d_dep = sqdist(getattr(u, "place", None), getattr(tgt, "place", None))
            d_drop = min(
                (sqdist(getattr(u, "place", None), getattr(d, "place", None))
                 for d in drops),
                default=-1,
            )
            lines.append(
                f"dep_qty={tq} d_dep={d_dep} d_drop={d_drop} mode={mode} cargo={cq}"
            )
        wood = c.resources[1] // 1000 if len(c.resources) > 1 else 0
        print(f"t={t // 1000:5d} {getattr(c, 'faction', '?'):>8} wood={wood:4d} "
              f"lumberjacks: " + " | ".join(lines))
