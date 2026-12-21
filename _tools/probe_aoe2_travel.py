"""AoE2 jl3: per-farmer travel distance and gather accounting."""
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
    p for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]

last_pos = {}
ticks = collections.Counter()
total = collections.Counter()
dist = collections.Counter()
# per (player, worker) -> target farm id seen
tgt_of = collections.defaultdict(set)
# gather slot availability probe
from soundrts.world_extractor import gather_slot_available

slot_block = collections.Counter()
mode_at = collections.Counter()

for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    for c in comps:
        total[c.id] += 1
        for w in getattr(c, "_workers", ()) or ():
            pos = (getattr(w, "x", 0), getattr(w, "y", 0))
            key = (c.id, w.id)
            prev = last_pos.get(key)
            if prev is not None:
                dist[key] += ((pos[0] - prev[0]) ** 2 + (pos[1] - prev[1]) ** 2) ** 0.5
            last_pos[key] = pos
            o = (getattr(w, "orders", None) or ())
            o = o[0] if o else None
            kw = getattr(o, "keyword", None)
            if kw != "gather":
                ticks[(c.id, w.id, kw or "idle")] += 1
                continue
            tgt = getattr(o, "target", None)
            tname = getattr(tgt, "type_name", None)
            mode = getattr(o, "mode", None)
            ticks[(c.id, w.id, f"{tname}:{mode}")] += 1
            if tname == "farm":
                tgt_of[(c.id, w.id)].add(getattr(tgt, "id", None))
                try:
                    ok = gather_slot_available(tgt, w)
                except Exception:
                    ok = True
                if not ok:
                    slot_block[(c.id, w.id)] += 1

sw = world.square_width
for c in comps:
    n = total[c.id]
    print(f"=== player {c.id} {getattr(c,'faction','?')} ticks={n} square_width={sw}")
    agg = collections.Counter()
    for (pid, wid, m), k in ticks.items():
        if pid == c.id:
            agg[m] += k
    for m, k in agg.most_common(14):
        print(f"   {m:26} {k:7d}  {100.0*k/max(1,n):5.1f}%")
    print("   -- per worker --")
    for (pid, wid), d in dist.items():
        if pid != c.id:
            continue
        far = [t for t in tgt_of[(pid, wid)] if t is not None]
        print(f"   w{wid}: dist={d:9.0f} ({d/max(1,sw):5.2f} squares) "
              f"farms={far} slotblocked={slot_block[(pid,wid)]}")
