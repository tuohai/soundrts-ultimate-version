"""AoE2 jl3: full AI state timeline (workers per deposit, buildings, enemy presence)."""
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
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 25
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

from soundrts.worldunit import Soldier

ticks = int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)
last = 0
for _ in range(ticks):
    world.update()
    t = world.time
    if t - last < 120000:
        continue
    last = t
    print(f"--- t={t} ---")
    for c in comps:
        blds = sorted(
            getattr(u, "type_name", "?")
            for u in c.units
            if getattr(u, "is_a_building", False)
        )
        sol = [u for u in c.units if isinstance(u, Soldier)]
        idle = list(getattr(c, "_idle_fighters", ()) or ())
        # worker deposit distribution
        dist = {}
        for w in c._workers:
            o = w.orders[0] if w.orders else None
            k = o.keyword if o else "idle"
            dist[k] = dist.get(k, 0) + 1
        ep = len(getattr(c, "_enemy_presence", ()) or ())
        print(
            f"  {getattr(c,'faction','?'):>8} upg={','.join(getattr(c,'upgrades',()) or ())} "
            f"res={[round(x/1000) for x in c.resources]} line={c._line_nb} "
            f"({c._plan[c._line_nb] if c._plan else ''}) "
            f"sol={len(sol)} idle_fight={len(idle)} enemy_pres={ep} "
            f"w={len(c._workers)}{dist} bld={blds}"
        )
