"""AoE2 jl3: trace the pending farm build site (why it never completes)."""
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

MAP = ROOT / "mods" / "aoe2" / "multi" / "jl3.txt"
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 12

world = World([], 42)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * 1000)
world._build_map()


class _StubInterface:
    def queue_srv_event(self, *a, **k):
        pass

    def __getattr__(self, name):
        return lambda *a, **k: None


human = DirectClient("idle_human", None)
human.faction = "britons"
human.alliance = "1"
human.interface = _StubInterface()
clients = [human]
for faction, alliance in [("franks", "2")]:
    c = DummyClient("intermediate")
    c.faction = faction
    c.alliance = alliance
    clients.append(c)
world.populate_map(clients, random_starts=False, equivalents=True)

comp = [
    p
    for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
][0]

last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 60000:
        continue
    last[0] = t
    sites = [
        u for u in getattr(comp, "units", ()) or ()
        if getattr(u, "type_name", "") in ("buildingsite", "build_site")
    ]
    print(f"== t={t//1000}s res={[round(x/1000) for x in comp.resources[:3]]} sites={len(sites)}")
    for s in sites:
        print(
            f"    site {getattr(s,'type_name','')} hp={getattr(s,'hp',None)} "
            f"progress={getattr(s,'construction_progress',None)} "
            f"orders={[getattr(o,'keyword',None) for o in (getattr(s,'orders',None) or [])]} "
            f"place={getattr(s,'place',None)}"
        )
    # who is building?
    for w in comp._workers:
        orders = getattr(w, "orders", None) or ()
        for o in orders:
            if getattr(o, "keyword", None) in ("build", "repair"):
                print(
                    f"    builder w at {getattr(w,'place',None)} "
                    f"order={getattr(o,'keyword',None)} "
                    f"target={getattr(getattr(o,'target',None),'type_name',None)}"
                )
    for b in getattr(comp, "units", ()) or ():
        if getattr(b, "type_name", "") == "farm":
            print(f"    FARM at {getattr(b,'place',None)} qty={getattr(b,'resource_qty',None)}")
