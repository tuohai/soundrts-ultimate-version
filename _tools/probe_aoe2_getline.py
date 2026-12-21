"""AoE2 jl3: trace the get-line execution for the intermediate AIs."""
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
    p for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]

# instrument: barracks build attempts and militia training
events = collections.defaultdict(list)

from soundrts.worldplayercomputer import Computer as _C  # noqa: E402

_orig_boto = _C.build_or_train_or_upgradeto_or_summon


def boto(self, t, nb=1):
    name = t if isinstance(t, str) else getattr(t, "__name__", "?")
    if name in ("barracks", "frank_barracks", "briton_barracks", "aoe_barracks"):
        events[self.id].append((world.time, "try_build_barracks"))
    return _orig_boto(self, t, nb)


_C.build_or_train_or_upgradeto_or_summon = boto

last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 60000:
        continue
    last[0] = t
    for c in comps:
        plan = getattr(c, "_plan", None) or []
        line = ""
        try:
            line = plan[c._line_nb]
        except Exception:
            pass
        saving = c._saving_food_for_age()
        pend = [mc.__name__ for mc in c._pending_production_makers(ignore_age_defer=True)]
        pend2 = [mc.__name__ for mc in c._pending_production_makers(ignore_age_defer=False)]
        print(f"[{t//1000:5d}s] p{c.id} {getattr(c,'faction','?'):9} "
              f"line={c._line_nb}:{line!r} saving={saving} "
              f"res={[round(x/1000) for x in c.resources[:3]]} "
              f"pend_ign={pend} pend={pend2} "
              f"wres={c._plan_wood_building_cost(ignore_age_defer=True)}")
print()
for c in comps:
    print(f"p{c.id} {getattr(c,'faction','?')}: barracks build attempts = {len(events[c.id])}")
    print("   first 10:", events[c.id][:10])
    bld = sorted(
        getattr(u, "type_name", "?")
        for u in getattr(c, "units", ()) or ()
        if getattr(u, "is_a_building", False)
    )
    army = sorted(
        getattr(u, "type_name", "?")
        for u in getattr(c, "units", ()) or ()
        if not getattr(u, "is_a_building", False)
    )
    print(f"   bld={bld}")
    print(f"   units={army}")
