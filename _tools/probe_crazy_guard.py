"""crazyMod: is the AI re-issuing 'go' orders every turn (thrashing the unit)?

Hypothesis: _send_units' "already ordered" guard compares a Square object to
a string id, so it never matches -> cancel_all_orders() + re-issue every AI
turn -> the unit restarts its path constantly and never arrives.
"""
from __future__ import annotations

import os
import sys
import warnings
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

saved = sys.argv
sys.argv = [saved[0] if saved else "probe"]
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    from soundrts import config
    from soundrts.definitions import VIRTUAL_TIME_INTERVAL
    from soundrts.lib.nofloat import PRECISION as P
    from soundrts.lib.resource import res
    from soundrts.world import World
    from soundrts.worldclient import DummyClient
    from soundrts.worldplayercomputer import Computer
sys.argv = saved

config.mods = "crazyMod9beta10"
res.set_mods("crazyMod9beta10")
res.load_rules_and_ai()

MAP = ROOT / "mods" / "crazyMod9beta10" / "multi" / "z5.txt"
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 6
SEED = int(sys.argv[2]) if len(sys.argv) else 42

# ---- instrument _send_units -------------------------------------------
orig_send = Computer._send_units
STATS = {"calls": 0, "skipped": 0, "reissued": 0, "guard_match": 0}


def _send_units(self, units, place):
    place = self._world_place_for_pathfinding(place)
    if place is None:
        return
    STATS["calls"] += 1
    for u in units:
        if u.place == place:
            continue
        if (
            u.orders
            and u.orders[-1].keyword == "go"
            and getattr(u.orders[-1], "target", None) == place.id
        ):
            STATS["guard_match"] += 1
        else:
            STATS["reissued"] += 1
    return orig_send(self, units, place)


Computer._send_units = _send_units

world = World([], SEED)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * P)
world._build_map()
clients = []
for i, fac in enumerate(["vermine", "robotique"], start=1):
    c = DummyClient("intermediate")
    c.faction = fac
    c.alliance = str(i)
    clients.append(c)
world.populate_map(clients, random_starts=False, equivalents=True)
comps = [
    p for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]
robot = next(c for c in comps if c.faction == "robotique")
zerg = next(c for c in comps if c.faction == "vermine")

last = None
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    notes = robot._hidden_building_notes_alive()
    if not notes:
        continue
    hp = notes[0].place
    # Demonstrate the broken comparison:
    sample = None
    for u in robot.units:
        if getattr(u, "is_a_building", False):
            continue
        for o in u.orders:
            if getattr(o, "target", None) is hp:
                sample = (o, u)
                break
        if sample:
            break
    if sample:
        o, u = sample
        tgt = o.target
        print(f"t={t/1000:>6.0f} order target type={type(tgt).__name__} "
              f"target.id={getattr(tgt,'id',None)!r} "
              f"place.id={hp.id!r} "
              f"guard_hit={tgt == hp.id} "
              f"same_object={tgt is hp}")
    if t > 200000:
        break

print()
print("STATS:", STATS)
