"""AoE2 jl3: per-worker gather efficiency.

Counts how much time each worker spends actually *gathering* (order mode
"gather") versus walking ("go_gather" / "bring_back" / "store"), and how many
GatherOrder objects are created (a new order resets the continuous
accumulator, so re-issues destroy gathering progress).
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
    from soundrts.definitions import VIRTUAL_TIME_INTERVAL, rules
    from soundrts.lib.resource import res
    from soundrts.world import World
    from soundrts.worldclient import DirectClient, DummyClient
    from soundrts.worldorders.gathering import GatherOrder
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

# Count GatherOrder creations.
created = collections.Counter()
_orig_init = GatherOrder.__init__


def _init(self, unit, args):
    _orig_init(self, unit, args)
    pid = getattr(getattr(unit, "player", None), "id", None)
    if pid is not None:
        created[pid] += 1


GatherOrder.__init__ = _init

mode_time = collections.defaultdict(collections.Counter)


def _sample():
    for c in comps:
        for w in getattr(c, "_workers", ()) or ():
            orders = getattr(w, "orders", None) or ()
            o = orders[0] if orders else None
            kw = getattr(o, "keyword", None)
            mode = getattr(o, "mode", None) if kw == "gather" else None
            tgt = None
            if kw == "gather":
                tgt = getattr(o, "target", None)
                tgt = getattr(tgt, "type_name", None)
            mode_time[c.id][(kw, mode, tgt)] += 1


last = [0]
prev_sample = [None]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    _sample()
    if t - last[0] < 120000:
        continue
    last[0] = t

for c in comps:
    print(f"=== {getattr(c,'faction','?')} id={c.id} vils={len(getattr(c,'_workers',()) or ())} "
          f"food={getattr(c,'resources',[0,0,0])[2]//1000} wood={getattr(c,'resources',[0,0,0])[1]//1000} "
          f"gatherorders_created={created.get(c.id, 0)}")
    # aggregate per target
    agg = collections.Counter()
    for (kw, mode, tgt), n in mode_time[c.id].items():
        agg[(kw, mode, tgt)] += n
    for k, n in agg.most_common(12):
        print(f"    {k}: {n}")
