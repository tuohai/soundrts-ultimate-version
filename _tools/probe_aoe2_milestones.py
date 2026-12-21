"""AoE2 jl3: milestone timeline for the intermediate AIs.

Reports, for every computer AI: when it clicked feudal, when its first
military building appeared, how many soldiers it owns, and when it first
issued an attack order.  This is the metric the user cares about ("the
computers never attack me within 30 minutes").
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


def _is_worker(tn):
    """AoE2 civ villagers are named frank_villager / briton_villager / …"""
    return (
        tn == "peasant"
        or "villager" in tn
        or "herdsman" in tn
        or tn in ("sheep", "wolf", "boar", "deer")
    )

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

# instrument: first attack order per AI
first_attack = {}
_orig_take = None
from soundrts.worldunit.worldcreature import Creature  # noqa: E402

_orig_take_order = Creature.take_order


def take_order(self, order, *a, **k):
    try:
        if order and str(order[0]) == "attack":
            owner = getattr(self, "player", None)
            if owner in comps and owner.id not in first_attack:
                tgt = getattr(self, "orders", None)
                first_attack[owner.id] = (world.time, getattr(self, "type_name", "?"))
    except Exception:
        pass
    return _orig_take_order(self, order, *a, **k)


Creature.take_order = take_order

state = {}
for c in comps:
    state[c.id] = {
        "feudal": None,
        "castle": None,
        "first_mil_bld": None,
        "first_soldier": None,
        "max_army": 0,
    }

last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 30000:
        continue
    last[0] = t
    for c in comps:
        st = state[c.id]
        ups = set(getattr(c, "upgrades", None) or ())
        if "feudal_age" in ups and st["feudal"] is None:
            st["feudal"] = t
        if "castle_age" in ups and st["castle"] is None:
            st["castle"] = t
        bl = []
        army = []
        for u in getattr(c, "units", ()) or ():
            tn = getattr(u, "type_name", "?")
            if getattr(u, "is_a_building", False):
                if tn in MIL_BUILDINGS:
                    bl.append(tn)
            else:
                if tn not in ("peasant", "sheep", "scout_cavalry", "wolf") and not _is_worker(tn):
                    army.append(tn)
        if bl and st["first_mil_bld"] is None:
            st["first_mil_bld"] = t
        if army and st["first_soldier"] is None:
            st["first_soldier"] = t
            st["first_soldier_types"] = sorted(army)
        st["max_army"] = max(st["max_army"], len(army))

print()
print(f"{'faction':>10} {'feudal':>8} {'castle':>8} {'milbld':>8} {'soldier':>8} "
      f"{'maxarmy':>8} {'attack':>8}  last_state")
for c in comps:
    st = state[c.id]
    fa = first_attack.get(c.id)
    fa_t = f"{fa[0]//1000}s" if fa else "-"
    res = [round(x / 1000) for x in getattr(c, "resources", ())]
    print(f"{getattr(c, 'faction', '?'):>10} "
          f"{(st['feudal']//1000 if st['feudal'] else '-'):>8} "
          f"{(st['castle']//1000 if st['castle'] else '-'):>8} "
          f"{(st['first_mil_bld']//1000 if st['first_mil_bld'] else '-'):>8} "
          f"{(st['first_soldier']//1000 if st['first_soldier'] else '-'):>8} "
          f"{st['max_army']:>8} {fa_t:>8}  res={res[:3]} line={c._line_nb}")
    print(f"      first_soldier_types={st.get('first_soldier_types')}")

print()
for c in comps:
    bl = sorted(
        getattr(u, "type_name", "?")
        for u in getattr(c, "units", ()) or ()
        if getattr(u, "is_a_building", False)
    )
    army = sorted(
        getattr(u, "type_name", "?")
        for u in getattr(c, "units", ()) or ()
        if not getattr(u, "is_a_building", False)
        and getattr(u, "type_name", "") not in ("peasant", "sheep", "scout_cavalry", "wolf")
        and not _is_worker(getattr(u, "type_name", ""))
    )
    farms = [
        (getattr(u, "resource_qty", 0) // 1000, getattr(u, "current_production_mode", None))
        for u in getattr(c, "units", ()) or ()
        if getattr(u, "type_name", "") == "farm"
    ]
    print(f"  {getattr(c, 'faction', '?')}: bld={bl} army={army} farms={farms}")
