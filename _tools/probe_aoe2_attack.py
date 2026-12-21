"""AoE2 attack-timeline harness (iteration tool).

Usage:  python _tools/probe_aoe2_attack.py <map> <minutes> <seed> [n_ai]

Reports, per computer AI: the feudal click time, the first military
building, the first trained soldier, the first attack order and the peak
army size.  This is the metric the user cares about ("the computers never
attack me within 30 minutes").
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
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 26
SEED = int(sys.argv[3]) if len(sys.argv) > 3 else 42
N_AI = int(sys.argv[4]) if len(sys.argv) > 4 else 3
MAP = ROOT / "mods" / "aoe2" / "multi" / MAPNAME

MIL_BUILDINGS = ("barracks", "archery_range", "stables", "workshop", "blacksmith")
CIV_BARRACKS = (
    "briton_barracks", "frank_barracks", "chinese_barracks", "mongol_barracks",
    "gothic_barracks", "turkish_barracks", "teuton_barracks", "spanish_barracks",
    "portuguese_barracks", "italian_barracks", "bulgarian_barracks",
    "byzantine_barracks", "armenian_barracks", "persian_barracks",
    "khmer_barracks", "malay_barracks", "vietnamese_barracks",
    "korean_barracks", "japanese_barracks", "hindustani_barracks",
    "mayan_barracks", "aztec_barracks", "inca_barracks", "mali_barracks",
    "ethiopian_barracks", "cuman_barracks", "slav_barracks", "lithuanian_barracks",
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


FACTIONS = ["franks", "britons", "franks", "britons", "franks"]
human = DirectClient("idle_human", None)
human.faction = "britons"
human.alliance = "1"
human.interface = _StubInterface()
clients = [human]
for i in range(N_AI):
    c = DummyClient("intermediate")
    c.faction = FACTIONS[i % len(FACTIONS)]
    c.alliance = str(i + 2)
    clients.append(c)
world.populate_map(clients, random_starts=False, equivalents=True)

comps = [
    p for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]
print(f"map={MAPNAME} seed={SEED} minutes={MINUTES} comps={len(comps)}")

first_attack = {}
from soundrts.worldunit.worldcreature import Creature  # noqa: E402

_orig_take_order = Creature.take_order


def take_order(self, order, *a, **k):
    try:
        if order and str(order[0]) == "attack":
            owner = getattr(self, "player", None)
            if owner in comps and owner.id not in first_attack:
                first_attack[owner.id] = world.time
    except Exception:
        pass
    return _orig_take_order(self, order, *a, **k)


Creature.take_order = take_order

state = {}
for c in comps:
    state[c.id] = {"feudal": None, "first_mil": None, "first_soldier": None,
                   "max_army": 0, "attacks": 0}

MIL = set(MIL_BUILDINGS) | set(CIV_BARRACKS)
last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 20000:
        continue
    last[0] = t
    for c in comps:
        st = state[c.id]
        ups = set(getattr(c, "upgrades", None) or ())
        if "feudal_age" in ups and st["feudal"] is None:
            st["feudal"] = t
        mil = False
        army = []
        for u in getattr(c, "units", ()) or ():
            tn = getattr(u, "type_name", "?")
            if getattr(u, "is_a_building", False):
                if tn in MIL:
                    mil = True
            elif tn not in ("peasant", "sheep", "scout_cavalry", "wolf",
                            "turkey", "cow", "sheep"):
                army.append(tn)
        if mil and st["first_mil"] is None:
            st["first_mil"] = t
        if army and st["first_soldier"] is None:
            st["first_soldier"] = t
        st["max_army"] = max(st["max_army"], len(army))
        st["attacks"] = max(st["attacks"], first_attack.get(c.id, 0))

print()
print(f"{'faction':>9} {'feudal':>8} {'milbld':>8} {'soldier':>8} {'attack':>8} "
      f"{'maxarmy':>8}  res(g/w/f)  vils farms")
for c in comps:
    st = state[c.id]
    r = list(getattr(c, "resources", ()) or [])
    res_s = f"{r[0]//1000 if len(r)>0 else 0}/{r[1]//1000 if len(r)>1 else 0}/{r[2]//1000 if len(r)>2 else 0}"
    farms = sum(
        1 for u in getattr(c, "units", ()) or ()
        if getattr(u, "type_name", "") in ("farm", "pasture")
    )
    vils = len(getattr(c, "_workers", ()) or ())
    print(f"{getattr(c, 'faction', '?'):>9} "
          f"{(st['feudal']//1000 if st['feudal'] else '-'):>8} "
          f"{(st['first_mil']//1000 if st['first_mil'] else '-'):>8} "
          f"{(st['first_soldier']//1000 if st['first_soldier'] else '-'):>8} "
          f"{(st['attacks']//1000 if st['attacks'] else '-'):>8} "
          f"{st['max_army']:>8}  {res_s:>12} {vils:>4} {farms:>5}")
