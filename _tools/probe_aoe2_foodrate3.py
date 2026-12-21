"""AoE2 jl3: food income rate + where the food comes from."""
from __future__ import annotations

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

prev = {}
last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 60000:
        continue
    last[0] = t
    print(f"===== t={t // 1000}s =====")
    for c in comps:
        r = list(getattr(c, "resources", ()) or ())
        food = r[2] if len(r) > 2 else 0
        pf = prev.get(c.id)
        delta = (food - pf) if pf is not None else 0
        prev[c.id] = food
        jobs = {}
        for u in getattr(c, "_workers", ()) or ():
            o = (getattr(u, "orders", None) or ())
            kw = getattr(o[0], "keyword", "?") if o else "idle"
            tgt = getattr(o[0], "target", None) if o else None
            tn = getattr(tgt, "type_name", "?") if tgt is not None else kw
            jobs[tn] = jobs.get(tn, 0) + 1
        farms = [
            (getattr(u, "resource_qty", 0) // 1000, getattr(u, "current_production_mode", None))
            for u in getattr(c, "units", ()) or ()
            if getattr(u, "type_name", "") == "farm"
        ]
        print(f"  {getattr(c, 'faction', '?'):>9} food={food // 1000} d60={delta // 1000} "
              f"res={[round(x / 1000) for x in r][:3]} line={c._line_nb}")
        print(f"      jobs={jobs} farms={farms}")
