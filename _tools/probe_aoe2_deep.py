"""AoE2 jl3: deep-dive on the intermediate AI food economy + army.

Reports per AI: worker count, farms, food/wood, age, military buildings,
military units, and the first *military* attack order (ignoring the early
scout exploration attacks).
"""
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
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 30
SEED = int(sys.argv[3]) if len(sys.argv) > 3 else 42
MAP = ROOT / "mods" / "aoe2" / "multi" / MAPNAME

MIL_BUILDINGS = ("barracks", "archery_range", "stables", "workshop", "blacksmith")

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
print(f"map={MAPNAME} seed={SEED} minutes={MINUTES} comps={len(comps)}")

from soundrts.worldunit.worldcreature import Creature  # noqa: E402

_orig_take_order = Creature.take_order
first_mil_attack = {}


def take_order(self, order, *a, **k):
    try:
        if order and str(order[0]) == "attack":
            owner = getattr(self, "player", None)
            tn = getattr(self, "type_name", "?")
            if owner in comps and tn not in ("scout_cavalry",) and owner.id not in first_mil_attack:
                first_mil_attack[owner.id] = (world.time, tn)
    except Exception:
        pass
    return _orig_take_order(self, order, *a, **k)


Creature.take_order = take_order


def is_worker(u):
    tn = getattr(u, "type_name", "?")
    if tn in ("peasant", "scout_cavalry", "wolf"):
        return True
    if tn.endswith("_villager"):
        return True
    return False


def mil_units(c):
    out = []
    for u in getattr(c, "units", ()) or ():
        if getattr(u, "is_a_building", False):
            continue
        tn = getattr(u, "type_name", "?")
        if is_worker(u) or tn in ("sheep", "boar", "deer", "lion", "bear"):
            continue
        out.append(tn)
    return out


rows = {}
for c in comps:
    rows[c.id] = {
        "feudal": None,
        "first_mil_bld": None,
        "max_army": 0,
        "max_food": 0,
        "max_wood": 0,
        "first_army": None,
        "max_farms": 0,
    }

last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 30000:
        continue
    last[0] = t
    for c in comps:
        st = rows[c.id]
        ups = set(getattr(c, "upgrades", None) or ())
        if "feudal_age" in ups and st["feudal"] is None:
            st["feudal"] = t
        r = getattr(c, "resources", ()) or ()
        food = r[2] if len(r) > 2 else 0
        wood = r[1] if len(r) > 1 else 0
        st["max_food"] = max(st["max_food"], food)
        st["max_wood"] = max(st["max_wood"], wood)
        bl = [
            u
            for u in getattr(c, "units", ()) or ()
            if getattr(u, "is_a_building", False)
            and getattr(u, "type_name", "?") in MIL_BUILDINGS
        ]
        if bl and st["first_mil_bld"] is None:
            st["first_mil_bld"] = t
        army = mil_units(c)
        if army and st["first_army"] is None:
            st["first_army"] = t
        st["max_army"] = max(st["max_army"], len(army))
        farms = [
            u
            for u in getattr(c, "units", ()) or ()
            if getattr(u, "type_name", "") == "farm"
        ]
        st["max_farms"] = max(st["max_farms"], len(farms))

print()
hdr = (f"{'faction':>9} {'feudal':>7} {'milbld':>7} {'army@':>7} {'maxarmy':>7} "
       f"{'maxfood':>8} {'maxwood':>8} {'maxfarm':>8} {'milatk':>8}")
print(hdr)
for c in comps:
    st = rows[c.id]
    fa = first_mil_attack.get(c.id)
    print(f"{getattr(c, 'faction', '?'):>9} "
          f"{(st['feudal']//1000 if st['feudal'] else '-'):>7} "
          f"{(st['first_mil_bld']//1000 if st['first_mil_bld'] else '-'):>7} "
          f"{(st['first_army']//1000 if st['first_army'] else '-'):>7} "
          f"{st['max_army']:>7} "
          f"{st['max_food']//1000:>8} {st['max_wood']//1000:>8} {st['max_farms']:>8} "
          f"{(fa[0]//1000 if fa else '-'):>8}")

print()
for c in comps:
    bl = sorted(
        getattr(u, "type_name", "?")
        for u in getattr(c, "units", ()) or ()
        if getattr(u, "is_a_building", False)
    )
    workers = sum(
        1 for u in getattr(c, "units", ()) or () if is_worker(u)
    )
    army = sorted(mil_units(c))
    farms = [
        (getattr(u, "resource_qty", 0) // 1000, getattr(u, "current_production_mode", None))
        for u in getattr(c, "units", ()) or ()
        if getattr(u, "type_name", "") == "farm"
    ]
    r = getattr(c, "resources", ()) or ()
    print(f"  {getattr(c, 'faction', '?')}: workers={workers} army={army} "
          f"farms={farms} res={[round(x/1000) for x in r[:3]]} line={c._line_nb}")
