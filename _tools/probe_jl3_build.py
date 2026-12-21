"""AoE2 jl3: trace build orders and buildingsite lifecycle."""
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
    from soundrts.worldunit.worldcreature import Creature

    sys.argv = saved

logging.disable(logging.WARNING)
config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()

MAP = ROOT / "mods" / "aoe2" / "multi" / "jl3.txt"
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 12

world = World([], 42)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * 1000)
world._build_map()


class _StubInterface:
    def queue_srv_event(self, *a, **k):
        pass

    def __getattr__(self, name):
        return lambda *a, **k: None


human = DirectClient("idle_human", None)
human.faction = "britons"
human.alliance = "1"
human.interface = _StubInterface()
clients = [human]
for faction, alliance in [("franks", "2")]:
    c = DummyClient("intermediate")
    c.faction = faction
    c.alliance = alliance
    clients.append(c)
world.populate_map(clients, random_starts=False, equivalents=True)

comp = [
    p
    for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
][0]

orig_take = Creature.take_order


def take(self, order, *a, **k):
    if getattr(self, "player", None) is comp and order:
        kw = str(order[0])
        if kw in ("build", "stop", "repair"):
            tgt = order[2] if len(order) > 2 else None
            print(
                f"  t={self.world.time//1000}s w@{getattr(self,'place',None)} "
                f"{kw} {order[1:3]} "
                f"prev={[getattr(o,'keyword',None) for o in (getattr(self,'orders',None) or [])]}"
            )
    return orig_take(self, order, *a, **k)


Creature.take_order = take

last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 60000:
        continue
    last[0] = t
    sites = [
        u for u in comp.units if getattr(u, "type_name", "") == "buildingsite"
    ]
    print(
        f"== t={t//1000}s res={[round(x/1000) for x in comp.resources[:3]]} "
        f"sites={[(getattr(s,'place',None), getattr(s,'hp',None)) for s in sites]}"
    )
