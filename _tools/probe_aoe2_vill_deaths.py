"""AoE2 jl3: why do the AI's own villagers die, and what did they attack?

Records the last order (and its target) of every villager before it dies.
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

from soundrts.worldunit.worldcreature import Creature  # noqa: E402

last_order = {}
_orig_take_order = Creature.take_order


def take_order(self, order, *a, **k):
    try:
        if order:
            tgt = order[1] if len(order) > 1 else None
            last_order[id(self)] = (
                str(order[0]),
                getattr(self, "type_name", "?"),
                getattr(tgt, "type_name", None),
                world.time // 1000,
            )
    except Exception:
        pass
    return _orig_take_order(self, order, *a, **k)


Creature.take_order = take_order

VILL = ("peasant", "frank_villager", "briton_villager", "chinese_villager")
known = {id(c): set() for c in comps}
deaths = Counter()
death_times = []

for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    for c in comps:
        cur = {id(u) for u in c.units if getattr(u, "type_name", "") in VILL}
        for gone in known[id(c)] - cur:
            info = last_order.pop(gone, None)
            key = (
                getattr(c, "faction", "?"),
                info[0] if info else "?",
                info[2] if info else None,
            )
            deaths[key] += 1
            death_times.append((t // 1000, key))
        known[id(c)] = cur
    if t % 120000 == 0:
        for c in comps:
            n = len([u for u in c.units if getattr(u, "type_name", "") in VILL])
            print(f"t={t // 1000:>6} {getattr(c, 'faction', '?'):>9} v={n} "
                  f"res={[round(x / 1000) for x in c.resources]} line={c._line_nb}")

print()
print("villager deaths (faction, last order, order target):")
for k, v in deaths.most_common():
    print(f"  {v:>4}  {k}")
print()
print("death times:")
for ts, k in death_times:
    print(f"  t={ts:>6}s {k}")
