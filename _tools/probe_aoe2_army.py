"""AoE2 jl3: why don't the intermediate AIs build an army?

Dumps per-AI buildings, production orders and plan state after the feudal
click, so we can see what the AI is (not) doing.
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
    from soundrts.definitions import VIRTUAL_TIME_INTERVAL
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
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 30
SEED = int(sys.argv[3]) if len(sys.argv) > 3 else 42
MAP = ROOT / "mods" / "aoe2" / "multi" / MAPNAME

from soundrts.lib.nofloat import PRECISION as P

world = World([], SEED)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * P)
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
players = list(world.players)
hp = players[0]
comps = [
    p
    for p in players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]
print(f"map={MAPNAME} seed={SEED} AIs={len(comps)}")

ticks = int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)
for _ in range(ticks):
    world.update()
    t = world.time
    if t % 180000 == 0:
        for c in comps:
            blds = sorted(
                getattr(u, "type_name", "?")
                for u in c.units
                if getattr(u, "is_a_building", False)
            )
            units = sorted(
                getattr(u, "type_name", "?")
                for u in c.units
                if not getattr(u, "is_a_building", False)
            )
            prod = []
            for u in c.units:
                orders = getattr(u, "orders", None) or ()
                if not orders:
                    continue
                o = orders[0]
                kw = getattr(o, "keyword", "?")
                if kw in ("gather", "go", "auto_explore", "idle"):
                    continue
                tgt = getattr(o, "target", None)
                prod.append(
                    f"{kw}:{getattr(tgt, 'type_name', None) or getattr(getattr(o, 'type', None), '__name__', None)}"
                )
            print(
                f"t={t:>8} {getattr(c, 'faction', '?'):>8} line={getattr(c, '_line_nb', '?')} "
                f"upg={','.join(getattr(c, 'upgrades', ()) or ())} "
                f"res={[int(x) for x in c.resources]}"
            )
            print(f"      bld={blds}")
            print(f"      units={units}")
            print(f"      orders={prod}")
