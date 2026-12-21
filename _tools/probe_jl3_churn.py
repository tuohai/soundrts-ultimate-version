"""AoE2 jl3: count AI take_order calls per second (order churn indicator)."""
from __future__ import annotations

import collections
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

from soundrts.worldunit.worldcreature import Creature

orig_take = Creature.take_order
counter = collections.Counter()
per_second = collections.Counter()


def take(self, order, *a, **k):
    if getattr(self, "player", None) is comp:
        kw = str(order[0]) if order else "?"
        counter[kw] += 1
        per_second[(self.world.time // 1000, kw)] += 1
    return orig_take(self, order, *a, **k)


Creature.take_order = take

for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()

print("total orders by kind:", dict(counter))
print()
by_sec = collections.Counter()
for (sec, kw), n in per_second.items():
    by_sec[sec] += n
worst = by_sec.most_common(15)
print("worst seconds (total orders):", worst)
print()
print("sample seconds:")
for sec in sorted(by_sec)[:20]:
    detail = {kw: n for (s, kw), n in per_second.items() if s == sec}
    print(f"  t={sec}s total={by_sec[sec]} {detail}")
