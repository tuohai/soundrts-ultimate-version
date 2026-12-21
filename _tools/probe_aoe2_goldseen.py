"""AoE2 jl3: is the gold mine at the AI's start square perceivable at all?"""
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
    from soundrts.definitions import VIRTUAL_TIME_INTERVAL
    from soundrts.lib.resource import res
    from soundrts.world import World
    from soundrts.worldclient import DirectClient, DummyClient
    from soundrts.worldplayercomputer import Computer
    from soundrts.worldresource import Deposit
sys.argv = saved

logging.disable(logging.WARNING)
config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()

MAP = ROOT / "mods" / "aoe2" / "multi" / "jl3.txt"
world = World([], 42)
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

print("=== all gold deposits in world ===")
all_deposits = [
    o for o in world.objects if isinstance(o, Deposit)
] if hasattr(world, "objects") else []
print(f"world.objects deposits: {len(all_deposits)}")
for o in all_deposits:
    if getattr(o, "resource_type", None) == "resource1":
        print(
            f"  {o.type_name} id={o.id} res={o.resource_qty} "
            f"place=({o.place.x // 1000},{o.place.y // 1000})"
        )

print()
print("=== AI known deposits at t=0 and t=120 ===")
for _ in range(int((120 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()

for c in comps:
    tc = None
    for u in getattr(c, "units", ()) or ():
        if getattr(u, "type_name", "") in ("town_center", "frank_town_center"):
            tc = u
    start = getattr(tc, "place", None)
    print(f"\n--- {c.faction} ai={c.id} start={start}")
    known = list(c.perception.union(getattr(c, "memory", ()) or ()))
    print(f"  known objects: {len(known)}")
    for o in known:
        if isinstance(o, Deposit):
            print(
                f"    DEPOSIT {o.type_name} rt={getattr(o, 'resource_type', None)} "
                f"qty={getattr(o, 'resource_qty', None)} "
                f"place=({o.place.x // 1000},{o.place.y // 1000})"
            )
        else:
            print(f"    {getattr(o, 'type_name', type(o).__name__)}")
    ok = c._known_ok_deposits()
    print(f"  _known_ok_deposits: {len(ok)}")
    for o in ok:
        print(
            f"    {o.type_name} rt={getattr(o, 'resource_type', None)} "
            f"place=({o.place.x // 1000},{o.place.y // 1000})"
        )
