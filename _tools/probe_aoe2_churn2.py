"""AoE2 jl3: measure per-villager food income and gather-order churn.

For each intermediate AI, count every gather order issued and every
``stop`` order issued, and measure net food income per minute.  A high
stop/gather ratio means villagers are repeatedly re-tasked and their
cargo in transit is thrown away.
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
    p
    for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]

from soundrts.worldunit.worldcreature import Creature  # noqa: E402

# Count gather/stop orders per comp, and how many were issued while the
# worker was already carrying food back.
stats = collections.defaultdict(collections.Counter)
cargo_loss_events = collections.Counter()
_orig_take_order = Creature.take_order


def take_order(self, order, *a, **k):
    try:
        owner = getattr(self, "player", None)
        if owner in comps:
            kw = str(order[0]) if order else ""
            stats[owner.id][kw] += 1
            if kw == "stop":
                cargo = getattr(self, "cargo", None)
                if cargo:
                    cargo_loss_events[owner.id] += 1
    except Exception:
        pass
    return _orig_take_order(self, order, *a, **k)


Creature.take_order = take_order

# Track the resource_type of each gather target so we can see what the
# villagers actually harvest (farm vs boar).
targets = collections.defaultdict(collections.Counter)
_orig_get = Computer._choose_gather_target_compute


def choose_gather_target_compute(self, worker, origin, resource_indices=None):
    r = _orig_get(self, worker, origin, resource_indices)
    try:
        owner = getattr(self, "player", None)
        if owner in comps:
            idx = self._target_resource_index(r) if r is not None else None
            targets[owner.id][idx] += 1
    except Exception:
        pass
    return r


Computer._choose_gather_target_compute = choose_gather_target_compute

print(f"map={MAPNAME} seed={SEED} minutes={MINUTES}")
last = [0]
prev_res = {}
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 60000:
        continue
    last[0] = t
    print(f"\n=== t={t // 1000}s ===")
    for c in comps:
        r = [round(x / 1000) for x in getattr(c, "resources", ())]
        pf = prev_res.get(c.id)
        d = r[2] - pf[2] if pf else 0
        prev_res[c.id] = r
        s = stats[c.id]
        print(
            f"  {c.faction:>8} res={r} dfood={d:>4} line={c._line_nb} "
            f"gather={s['gather']} stop={s['stop']} pick={s['pickup']} "
            f"cargo_lost={cargo_loss_events[c.id]} tgt={dict(targets[c.id])}"
        )
        s.clear()
        cargo_loss_events[c.id] = 0
