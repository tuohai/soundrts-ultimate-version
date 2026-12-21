"""AoE2 jl3: log every resource spend by the intermediate AI."""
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
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 6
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
target = comps[-1]

from soundrts.worldplayerbase.resources import ResourcesMixin

_orig_pay = ResourcesMixin.pay
spends = Counter()


def pay(self, cost, *a, **k):
    if self is target and cost:
        spends[tuple(int(c) for c in cost)] += 1
    return _orig_pay(self, cost, *a, **k)


ResourcesMixin.pay = pay

_orig_build = Computer.build_or_train_or_upgradeto_or_summon
builds = []


def build(self, t):
    if self is target:
        builds.append((world.time // 1000, getattr(t, "type_name", str(t))))
    return _orig_build(self, t)


Computer.build_or_train_or_upgradeto_or_summon = build

last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 60000:
        continue
    last[0] = t
    print(f"--- t={t//1000}s res={[round(x/1000) for x in target.resources]} "
          f"line={target._line_nb}")

print()
print("=== spends (cost tuple -> count) ===")
for k, v in spends.most_common():
    print(f"  {k}: {v}")

print()
print("=== builds ===")
for b in builds:
    print(f"  t={b[0]}s {b[1]}")
