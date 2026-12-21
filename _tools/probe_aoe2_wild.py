"""AoE2 jl3: what kills the AI's villagers, and where are the dangers?

Prints, for every intermediate AI: the workers' current task, the nearby
hostile wildlife (wolves) and the buildings they own.
"""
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
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 10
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
    p
    for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]

WILD = ("wolf", "boar", "lion", "bear", "deer", "sheep")


def describe(u):
    orders = getattr(u, "orders", None) or ()
    if not orders:
        return "idle"
    o = orders[0]
    tgt = getattr(o, "target", None)
    return f"{getattr(o, 'keyword', '?')}:{getattr(tgt, 'type_name', None)}"


for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t % 120000:
        continue
    print(f"=== t={t // 1000}s ===")
    for c in comps:
        tc = next(
            (u for u in c.units if getattr(u, "type_name", "") == "town_center"),
            None,
        )
        pos = getattr(tc, "place", None)
        px, py = (getattr(pos, "x", 0), getattr(pos, "y", 0)) if pos else (0, 0)
        wild = []
        for u in world.units:
            tn = getattr(u, "type_name", "")
            if tn not in WILD:
                continue
            owner = getattr(u, "player", None)
            p = getattr(u, "place", None)
            d = abs(getattr(p, "x", 0) - px) + abs(getattr(p, "y", 0) - py)
            if d <= 12:
                wild.append((tn, d, getattr(owner, "faction", "?")))
        wild.sort(key=lambda x: x[1])
        workers = [
            u for u in c.units if not getattr(u, "is_a_building", False)
        ]
        tasks = Counter(describe(u) for u in workers)
        print(f"  {getattr(c, 'faction', '?'):>9} @({px},{py}) n={len(workers)} "
              f"res={[round(x / 1000) for x in c.resources]} line={c._line_nb}")
        print(f"      tasks={dict(tasks)}")
        print(f"      wild={wild[:8]}")
