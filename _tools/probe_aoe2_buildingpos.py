"""AoE2 jl3: where does the AI put its buildings (farm distance to mill/TC)?"""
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

for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()

for ci, c in enumerate(comps):
    print(f"--- AI{ci} {c.faction} t={world.time // 1000}s ---")
    units = list(getattr(c, "units", ()) or ())
    base = None
    for u in units:
        if "town_center" in (getattr(u, "type_name", "") or ""):
            base = u.place
            break
    for u in units:
        if not getattr(u, "is_a_building", False):
            continue
        p = u.place
        d = (
            abs(p.x - base.x) + abs(p.y - base.y)
            if (p is not None and base is not None)
            else -1
        )
        print(f"   {u.type_name:<18} at ({p.x},{p.y}) dist_to_tc={d // 1000} squares")
    # workers: where do they stand?
    for u in units:
        if getattr(u, "is_a_building", False):
            continue
        orders = getattr(u, "orders", None) or ()
        if not orders:
            continue
        o = orders[0]
        if o.keyword != "gather":
            continue
        tgt = getattr(o, "target", None)
        tp = getattr(tgt, "place", None)
        d = (
            abs(tp.x - u.place.x) + abs(tp.y - u.place.y)
            if (tp is not None and u.place is not None)
            else -1
        )
        print(
            f"   worker {u.type_name} gathering {getattr(tgt, 'type_name', None)}"
            f" dist={d // 1000} squares mode={getattr(o, 'mode', None)}"
        )
