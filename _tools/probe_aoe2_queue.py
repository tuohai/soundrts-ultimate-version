"""AoE2 jl3: is the worker's order HEAD an imperative order, with gather orders
queued behind it?  If so, every "is this worker already gathering?" guard
(which reads orders[0]) sees 'attack' and re-tasks the worker every turn.
"""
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
MINUTES = float(sys.argv[2]) if len(sys.argv) > 2 else 8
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

head_stats = collections.Counter()
queue_stats = collections.Counter()
gather_behind = collections.Counter()
ticks = 0

for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    ticks += 1
    for ci, c in enumerate(comps):
        for u in getattr(c, "units", ()) or ():
            tn = getattr(u, "type_name", "") or ""
            if "villager" not in tn and tn not in ("peasant", "herdsman"):
                continue
            orders = getattr(u, "orders", None) or ()
            if not orders:
                head_stats[(ci, "none")] += 1
                continue
            h = orders[0]
            kw = getattr(h, "keyword", "?")
            imp = bool(getattr(h, "is_imperative", False))
            head_stats[(ci, f"{kw}{'*' if imp else ''}")] += 1
            queue_stats[len(orders)] += 1
            if len(orders) > 1:
                # is there a gather order queued behind a non-gather head?
                behind = [getattr(o, "keyword", None) for o in orders[1:]]
                if "gather" in behind:
                    gather_behind[(ci, kw, len(orders))] += 1

print(f"=== {MAPNAME} {MINUTES}min  ticks={ticks} ===")
print("head order per worker (tick samples):")
agg = collections.Counter()
for (ci, k), n in head_stats.items():
    agg[k] += n
for k, n in agg.most_common():
    print(f"   {k:<22} {n}")
print(f"   worker queue length distribution: {dict(sorted(queue_stats.items()))}")
print("gather order QUEUED BEHIND a non-gather head:")
for (ci, kw, ql), n in gather_behind.most_common(20):
    print(f"   AI{ci} head={kw:<14} qlen={ql}  {n} samples")
