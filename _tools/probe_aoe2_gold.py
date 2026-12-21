"""AoE2 jl3: does the AI ever build a gold mining camp, and why not?"""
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
sys.argv = saved

logging.disable(logging.WARNING)
config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()

MAPNAME = sys.argv[1] if len(sys.argv) > 1 else "jl3.txt"
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 12
SEED = int(sys.argv[3]) if len(sys.argv) > 3 else 42
MAP = ROOT / "mods" / "aoe2" / "multi" / MAPNAME

from soundrts.lib.nofloat import PRECISION as P

world = World([], SEED)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * P)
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
players = list(world.players)
hp = players[0]
comps = [
    p
    for p in players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]

# instrument
for c in comps:
    orig = c._ensure_deposit_supply

    def make(orig=orig, c=c):
        def patched(resource_index):
            storage = c._storage_type_for_resource(resource_index)
            blocked = False
            if storage:
                sc = __import__("soundrts.definitions", fromlist=["rules"]).rules.unit_class(storage)
                cost = getattr(sc, "cost", None) or () if sc is not None else ()
                stores = tuple(getattr(sc, "storable_resource_types", ()) or ()) if sc is not None else ()
                blocked = c._warehouse_spend_blocked_by_wood_reserve(cost, stores=stores)
            print(
                f"  ensure_deposit_supply({resource_index}) storage={storage} "
                f"blocked={blocked} wood={int(c.resources[1])} "
                f"wood_below_pending={c._wood_below_pending_building()} "
                f"reserve={c._plan_expensive_wood_reserve(ignore_age_defer=True)}"
            )
            return orig(resource_index)

        return patched

    c._ensure_deposit_supply = make()

ticks = int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)
last = -1
for _ in range(ticks):
    world.update()
    t = world.time
    if t // 60000 != last:
        last = t // 60000
        print(f"--- t={t} ---")
        for c in comps:
            blds = sorted(
                getattr(u, "type_name", "?")
                for u in c.units
                if getattr(u, "is_a_building", False)
            )
            print(
                f"  {getattr(c,'faction','?'):>8} line={getattr(c,'_line_nb','?')} "
                f"upg={','.join(getattr(c,'upgrades',()) or ())} "
                f"res={[int(x) for x in c.resources]} bld={blds}"
            )
