"""AoE2 jl3: what are the workers' non-gather orders actually doing?"""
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

# per (player, worker, keyword, target-desc) sample counts
cnt = collections.Counter()
tot = collections.Counter()
site_state = collections.Counter()

for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    for c in comps:
        tot[c.id] += 1
        for w in getattr(c, "_workers", ()) or ():
            o = (getattr(w, "orders", None) or ())
            o = o[0] if o else None
            kw = getattr(o, "keyword", None) or "none"
            tgt = getattr(o, "target", None)
            desc = getattr(tgt, "type_name", None) or "-"
            if tgt is not None:
                desc += f"@id{getattr(tgt, 'id', '?')}"
                desc += f"/hp{getattr(tgt, 'hp', '?')}"
                desc += f"/max{getattr(tgt, 'hp_max', '?')}"
                desc += f"/site={getattr(tgt, '_self_construct', None)}"
                desc += f"/ords={len(getattr(tgt, 'orders', ()) or ())}"
            cnt[(c.id, w.id, kw, desc)] += 1
            if kw == "repair":
                site_state[(c.id, getattr(tgt, "id", None),
                            getattr(tgt, "hp", None),
                            getattr(tgt, "hp_max", None),
                            getattr(tgt, "_self_construct", None))] += 1

for c in comps:
    print(f"=== player {c.id} {getattr(c,'faction','?')} ticks={tot[c.id]}")
    agg = collections.Counter()
    for (pid, wid, kw, desc), k in cnt.items():
        if pid == c.id:
            agg[(kw, desc)] += k
    for (kw, desc), k in agg.most_common(20):
        print(f"   {kw:10} {desc:52} {k:7d} {100.0*k/max(1,tot[c.id]):5.1f}%")
print("--- repair targets ---")
for k, v in site_state.most_common(20):
    print("  ", k, v)
