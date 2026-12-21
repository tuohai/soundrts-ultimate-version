"""AoE2 jl3: full order-queue state around every gather order for one worker.

The thrashing worker alternated farm <-> wood every 3 seconds.  This probe
dumps the *whole* order queue before and after each take_order so we can see
whether the imperative head (attack) hides the queued gather order.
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
comp_of = {}
for ci, c in enumerate(comps):
    for u in getattr(c, "units", ()) or ():
        comp_of[id(u)] = ci

from soundrts.worldunit.world_order import CreatureOrders

_orig_take = CreatureOrders.take_order
events = []


def _q(unit):
    out = []
    for o in getattr(unit, "orders", None) or ():
        kw = getattr(o, "keyword", "?")
        imp = "!" if getattr(o, "is_imperative", False) else ""
        tgt = getattr(o, "target", None)
        tn = getattr(tgt, "type_name", None)
        out.append(f"{kw}{imp}({tn})")
    return " ".join(out) if out else "-"


def _patched_take(self, order, *a, **kw):
    ci = comp_of.get(id(self))
    if ci is not None and isinstance(order, (list, tuple)) and order and order[0] == "gather":
        before = _q(self)
        cargo = getattr(self, "cargo", None)
        r = _orig_take(self, order, *a, **kw)
        events.append(
            (
                world.time,
                ci,
                getattr(self, "type_name", None),
                before,
                _q(self),
                None if cargo is None else cargo[1],
                tuple(a),
                tuple(sorted(kw.items())) if kw else (),
            )
        )
        return r
    return _orig_take(self, order, *a, **kw)


CreatureOrders.take_order = _patched_take

for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()

# focus on the worker with the most events
per = collections.Counter((e[0], e[2]) for e in events)
worst = per.most_common(1)[0]
print(f"=== worst worker: AI{worst[0][0]} {worst[0][1]} with {worst[1]} gather orders ===")
shown = 0
for e in events:
    if e[0] != worst[0][0]:
        continue
    t, ci, tn, before, after, cargo, a, kw = e
    print(f"  t={t // 1000:>4}s cargo={cargo}")
    print(f"      before: {before}")
    print(f"      after : {after}")
    print(f"      args={a} kw={kw}")
    shown += 1
    if shown >= 14:
        break
