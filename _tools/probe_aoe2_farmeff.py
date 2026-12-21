"""AoE2 jl3: per-farmer gather efficiency (fraction of time in 'gather')."""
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

# Count world ticks per (worker, mode).
ticks = collections.Counter()
total_ticks = collections.Counter()


def sample():
    for c in comps:
        total_ticks[c.id] += 1
        for w in getattr(c, "_workers", ()) or ():
            o = getattr(w, "orders", None) or ()
            if not o:
                ticks[(c.id, w.id, "idle")] += 1
                continue
            kw = getattr(o[0], "keyword", None)
            if kw != "gather":
                ticks[(c.id, w.id, kw)] += 1
                continue
            tgt = getattr(o[0], "target", None)
            tname = getattr(tgt, "type_name", None)
            mode = getattr(o[0], "mode", None)
            ticks[(c.id, w.id, f"{tname}:{mode}")] += 1


for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    sample()

for c in comps:
    n = total_ticks[c.id]
    agg = collections.Counter()
    for (pid, wid, m), k in ticks.items():
        if pid == c.id:
            agg[m] += k
    print(f"=== player {c.id} ticks={n}")
    for m, k in agg.most_common(12):
        print(f"   {m:22} {k:7d}  {100.0*k/max(1,n):5.1f}%")
