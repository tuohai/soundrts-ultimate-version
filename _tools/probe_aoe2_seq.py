"""AoE2 jl3: log the exact sequence of gather targets for the thrashing worker."""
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
comp_of = {}
for ci, c in enumerate(comps):
    for u in getattr(c, "units", ()) or ():
        comp_of[id(u)] = ci

from soundrts.worldunit.world_order import CreatureOrders

_orig_take = CreatureOrders.take_order
seq = collections.defaultdict(list)   # (ci,uid) -> [(t, target, cargo, q_len)]
queue_depth = collections.Counter()


def _patched_take(self, order, *a, **kw):
    ci = comp_of.get(id(self))
    if ci is not None and isinstance(order, (list, tuple)) and order and order[0] == "gather":
        try:
            tgt = self.player.get_object_by_id(order[1]) if len(order) > 1 else None
        except Exception:
            tgt = None
        cargo = getattr(self, "cargo", None)
        seq[(ci, id(self))].append(
            (
                world.time,
                getattr(tgt, "type_name", None),
                getattr(tgt, "id", None),
                None if cargo is None else cargo[1],
                len(getattr(self, "orders", ()) or ()),
            )
        )
    return _orig_take(self, order, *a, **kw)


CreatureOrders.take_order = _patched_take

maxq = collections.Counter()
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    for ci, c in enumerate(comps):
        for u in getattr(c, "units", ()) or ():
            n = len(getattr(u, "orders", ()) or ())
            if n > maxq[(ci, id(u))]:
                maxq[(ci, id(u))] = n

SQ = world.square_width
for (ci, uid), events in sorted(seq.items(), key=lambda x: -len(x[1])):
    if len(events) < 5:
        continue
    print(f"=== AI{ci} worker {uid}: {len(events)} gather orders ===")
    # show first 30 and the target switch pattern
    switches = collections.Counter()
    prev = None
    for t, tn, tid, cargo, ql in events:
        if prev is not None and tid != prev:
            switches[(prev_tn, tn)] += 1
        prev, prev_tn = tid, tn
    print("   target switches (from -> to):")
    for (a, b), n in switches.most_common(8):
        print(f"      {a} -> {b}: {n}")
    print("   first 24 events (t, target, cargo, queue_len):")
    for t, tn, tid, cargo, ql in events[:24]:
        print(f"      t={t // 1000:>4}s {str(tn):<12} cargo={cargo} q={ql}")
    print(f"   max queue depth for this worker: {maxq[(ci, uid)]}")
