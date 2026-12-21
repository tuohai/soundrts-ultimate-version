"""AoE2 jl3: how often is a gather order RE-ISSUED, and what does that cost?

For each worker we track the number of gather orders *queued* (not just the
head).  A re-issue of a gather order resets the continuous-gather accumulator
(_cont_accum) and throws away the cargo in transit, so a worker that gets
re-tasked every AI turn never delivers food.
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
    from soundrts.worldorders import gathering as G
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

# ---- patch take_order on the unit to see re-issues ----
from soundrts.worldunit.world_order import CreatureOrders

_orig_take = CreatureOrders.take_order

issued = collections.Counter()          # (ci, unit) -> n gather orders issued
same_target = collections.Counter()     # re-issue with SAME target
diff_target = collections.Counter()
cargo_lost = collections.Counter()      # re-issue while carrying cargo
last_target = {}
queue_len = collections.Counter()
ai_turns = collections.Counter()


def _patched_take(self, order, *a, **kw):
    try:
        kw2 = dict(a[0]) if a and isinstance(a[0], dict) else {}
    except Exception:
        kw2 = {}
    o = order
    if isinstance(o, (list, tuple)) and o and o[0] == "gather":
        ci = comp_of.get(id(self))
        if ci is not None:
            key = (ci, id(self))
            issued[key] += 1
            try:
                tgt = self.player.get_object_by_id(o[1]) if len(o) > 1 else None
            except Exception:
                tgt = None
            tid = id(tgt)
            prev = last_target.get(key)
            if prev is not None:
                if prev == tid:
                    same_target[key] += 1
                else:
                    diff_target[key] += 1
            last_target[key] = tid
            cargo = getattr(self, "cargo", None)
            if cargo is not None:
                cargo_lost[key] += 1
    return _orig_take(self, order, *a, **kw)


CreatureOrders.take_order = _patched_take

# count AI turns
_orig_world_update = type(world).update
_ai_turn_count = [0]


for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()

print(f"=== {MAPNAME} seed={SEED} {MINUTES}min ===")
for ci, c in enumerate(comps):
    print(f"--- AI{ci} {c.faction} ---")
    rows = []
    for (c2, uid), n in issued.items():
        if c2 != ci:
            continue
        rows.append(
            (
                n,
                same_target.get((c2, uid), 0),
                diff_target.get((c2, uid), 0),
                cargo_lost.get((c2, uid), 0),
            )
        )
    rows.sort(reverse=True)
    print("   worker: gather_issued same_tgt diff_tgt reissued_while_carrying")
    for n, s, d, cl in rows[:12]:
        print(f"      issued={n:<5} same={s:<5} diff={d:<5} cargo_lost={cl}")
    print(f"   TOTAL gather orders issued by AI{ci}: {sum(r[0] for r in rows)}")
