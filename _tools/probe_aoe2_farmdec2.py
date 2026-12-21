"""AoE2 jl3: why does no farm ever enter 'auto' production mode?

In ``_idle_resource_buildings_produce`` a farm only gets
``start_automatic_cultivate`` when it is empty (resource_qty == 0) and
not producing.  But a farm starts *full* (175), so it is never started;
when it finally empties, the AI may already have flipped
``current_production_mode`` to None, so the engine never auto-restarts
it and the farm stays empty forever.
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
    from soundrts.definitions import VIRTUAL_TIME_INTERVAL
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
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 20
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

# Instrument the AI's farm-production decision.
reasons = collections.Counter()
_orig = Computer._idle_resource_buildings_produce


def idle_resource_buildings_produce(self):
    for u in getattr(self, "units", ()) or ():
        if not getattr(u, "is_a_building", False):
            continue
        if not getattr(u, "auto_cultivate", 0):
            continue
        keep = self._should_keep_farms_producing()
        prod = getattr(u, "production_cost", None)
        if prod is None:
            prod = getattr(getattr(u, "type", None), "production_cost", None)
        prod = prod or ()
        steal = self._would_spend_past_plan_building(prod, ignore_age_defer=True)
        mode = getattr(u, "current_production_mode", None)
        qty = getattr(u, "resource_qty", 0)
        producing = bool(getattr(u, "is_producing", False))
        orders = bool(getattr(u, "orders", ()))
        if not keep or steal:
            key = ("skip", "not_keep" if not keep else "steal_wood")
        elif producing or orders:
            key = ("skip", "busy")
        elif qty > 0:
            key = ("skip", "not_empty")
        elif not self._can_afford_production_cost(u):
            key = ("skip", "cannot_afford")
        else:
            key = ("start", "-")
        reasons[(self.id, key)] += 1
    return _orig(self)


Computer._idle_resource_buildings_produce = idle_resource_buildings_produce

# Track mode transitions on farms.
from soundrts.worldunit.worldcreature import BuildingSite  # noqa: E402

transitions = collections.Counter()


def farm_mode_watch():
    for c in comps:
        for u in getattr(c, "units", ()) or ():
            if getattr(u, "type_name", "") != "farm":
                continue
            key = (
                c.id,
                getattr(u, "current_production_mode", None),
                bool(getattr(u, "is_producing", False)),
                getattr(u, "resource_qty", 0),
            )
            transitions[key] += 1


print(f"map={MAPNAME} seed={SEED} minutes={MINUTES}")
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    farm_mode_watch()

print()
print("--- farm decision reasons (per AI) ---")
for (cid, key), n in sorted(reasons.items(), key=lambda kv: -kv[1]):
    print(f"  {n:6d}  ai={cid} {key}")

print()
print("--- farm mode snapshots ---")
for (cid, mode, producing, qty), n in sorted(transitions.items(), key=lambda kv: -kv[1]):
    print(f"  {n:6d}  ai={cid} mode={mode} producing={producing} qty={qty}")
