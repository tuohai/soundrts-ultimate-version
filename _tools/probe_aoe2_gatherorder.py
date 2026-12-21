"""AoE2 jl3: instrument GatherOrder itself.

For every new gather order on a food target, record:
  * the tile distance between the worker and the target at issue time
  * how long the order stayed in each mode (go_gather / gather / bring_back /
    store)
  * how much food was actually delivered
  * whether the order was replaced by a *new* gather order while the worker
    still had cargo (the "re-issue resets the accumulator" bug)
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
comp_of = {id(u): ci for ci, c in enumerate(comps) for u in getattr(c, "units", ()) or ()}

SQ = world.square_width

# ---- patch GatherOrder.execute to record a trace per order instance ----
_orig_exec = G.GatherOrder.execute
_orig_queued = G.GatherOrder.on_queued

traces = []          # list of dicts
live = {}            # id(unit) -> trace


def _tiles(a, b):
    if a is None or b is None:
        return -1
    return (abs(a.x - b.x) + abs(a.y - b.y)) // SQ


def _patched_queued(self):
    _orig_queued(self)
    u = self.unit
    ci = comp_of.get(id(u))
    if ci is None:
        return
    tp = getattr(self.target, "place", None)
    tr = {
        "ci": ci,
        "unit": id(u),
        "target": getattr(self.target, "type_name", None),
        "tgt_id": id(self.target),
        "dist": _tiles(getattr(u, "place", None), tp),
        "t0": world.time,
        "modes": collections.Counter(),
        "mode": None,
        "mode_t": world.time,
        "cargo_at_end": None,
        "delivered": 0,
    }
    traces.append(tr)
    live[id(u)] = tr


def _patched_exec(self):
    tr = live.get(id(self.unit))
    if tr is not None:
        now = world.time
        mode = getattr(self, "mode", None)
        if mode != tr["mode"]:
            tr["modes"][tr["mode"] or "init"] += now - tr["mode_t"]
            tr["mode"] = mode
            tr["mode_t"] = now
    _orig_exec(self)


G.GatherOrder.on_queued = _patched_queued
G.GatherOrder.execute = _patched_exec

for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()

# finalise mode timers
for tr in traces:
    tr["modes"][tr["mode"] or "init"] += world.time - tr["mode_t"]

print(f"=== {MAPNAME} seed={SEED} {MINUTES}min : {len(traces)} gather orders ===")
for ci, c in enumerate(comps):
    mine = [t for t in traces if t["ci"] == ci]
    if not mine:
        continue
    print(f"--- AI{ci} {c.faction}: {len(mine)} orders ---")
    bytgt = collections.Counter()
    dists = collections.Counter()
    for t in mine:
        bytgt[t["target"]] += 1
        dists[t["dist"]] += 1
    print(f"   targets: {dict(bytgt)}")
    print(f"   tile-dist to target at issue: {dict(sorted(dists.items()))}")
    # per-order mode breakdown
    agg = collections.Counter()
    for t in mine:
        for m, dt in t["modes"].items():
            agg[m] += dt
    tot = sum(agg.values()) or 1
    print("   mode time (all orders):")
    for m, dt in agg.most_common():
        print(f"      {m:<14} {dt / 1000.0:9.1f}s ({100.0 * dt / tot:5.1f}%)")
    # orders per worker
    per_worker = collections.Counter(t["unit"] for t in mine)
    print(f"   orders per worker: {sorted(per_worker.values(), reverse=True)}")
    # long go_gather orders (suspicious)
    longs = sorted(
        (t for t in mine if t["target"] == "farm"),
        key=lambda t: -t["modes"].get("go_gather", 0),
    )[:6]
    print("   slowest farm orders:")
    for t in longs:
        print(
            f"      dist={t['dist']} tiles  "
            + "  ".join(
                f"{m}={dt / 1000.0:.1f}s" for m, dt in t["modes"].most_common()
            )
        )
