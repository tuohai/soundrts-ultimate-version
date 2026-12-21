"""AoE2 jl3: why do workers spend so much time on 'repair' (building sites)?

Prints, every 20 s, for each computer AI:
  * building sites: type, hp/hp_max, position, distance to TC, how many
    workers are ordered to repair them, and the site age.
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
MINUTES = float(sys.argv[2]) if len(sys.argv) > 2 else 10
SEED = int(sys.argv[3]) if len(sys.argv) > 3 else 42
MAP = ROOT / "mods" / "aoe2" / "multi" / MAPNAME


class _StubInterface:
    def queue_srv_event(self, *args, **kwargs):
        pass

    def __getattr__(self, name):
        return lambda *a, **k: None


world = World([], SEED)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * 1000)
world._build_map()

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
    p
    for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]

born = {}
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t % 20000:
        continue
    print(f"===== t={t // 1000}s =====")
    for ci, c in enumerate(comps):
        units = list(getattr(c, "units", ()) or ())
        tcs = [
            u
            for u in units
            if "town_center" in (getattr(u, "type_name", "") or "")
        ]
        tc = tcs[0].place if tcs else None
        sites = [u for u in units if getattr(u, "is_a_building", False) and getattr(u, "hp", 0) < getattr(u, "hp_max", 0)]
        # workers ordered to repair
        repairing = {}
        for u in units:
            orders = getattr(u, "orders", None) or ()
            if not orders:
                continue
            o = orders[0]
            if getattr(o, "keyword", None) == "repair":
                tgt = getattr(o, "target", None)
                repairing[id(tgt)] = repairing.get(id(tgt), 0) + 1
        parts = []
        for s in sites:
            if id(s) not in born:
                born[id(s)] = t
            age = (t - born[id(s)]) // 1000
            p = s.place
            d = (
                abs(p.x - tc.x) + abs(p.y - tc.y)
                if (p is not None and tc is not None)
                else -1
            )
            parts.append(
                f"{getattr(s, 'type_name', '?')}({s.hp}/{s.hp_max}"
                f",age={age}s,d={d // 1000},rep={repairing.get(id(s), 0)})"
            )
        print(f"  AI{ci} {c.faction:>8} food={c.resources[2] // 1000} "
              f"wood={c.resources[1] // 1000} line={c._line_nb} sites={parts}")
