"""AoE2 jl3: per-worker gather cycle timing (why is the farm harvest so slow?)."""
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
MINUTES = float(sys.argv[2]) if len(sys.argv) > 2 else 6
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
WATCH = comps[1]

last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 10000:
        continue
    last[0] = t
    farms = {
        id(u): u
        for u in getattr(WATCH, "units", ()) or ()
        if getattr(u, "type_name", "") == "farm"
    }
    print(f"--- t={t // 1000}s ---")
    for u in getattr(WATCH, "units", ()) or ():
        if getattr(u, "is_a_building", False):
            continue
        orders = getattr(u, "orders", ()) or ()
        cargo = getattr(u, "cargo", None)
        if not orders:
            print(f"   {u.type_name}#{u.id}: NO ORDER cargo={cargo}")
            continue
        o = orders[0]
        tgt = getattr(o, "target", None)
        mode = getattr(o, "mode", None)
        cargo = getattr(u, "cargo", None)
        extra = ""
        if id(tgt) in farms:
            f = farms[id(tgt)]
            extra = f" farm_qty={getattr(f, 'resource_qty', 0)}"
        elif tgt is not None:
            extra = f" tgt={getattr(tgt, 'type_name', None)}"
        print(
            f"   {u.type_name}#{u.id}: {getattr(o, 'keyword', '?')}/{mode}"
            f" cargo={cargo}{extra}"
        )
    for f in farms.values():
        print(
            f"   FARM#{f.id} qty={getattr(f, 'resource_qty', 0)}"
            f" mode={getattr(f, 'current_production_mode', None)}"
            f" place={getattr(getattr(f, 'place', None), 'id', None)}"
        )
