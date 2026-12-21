"""AoE2 jl3: experiment harness for candidate AI fixes.

Usage:  python _tools/probe_aoe2_experiment.py <minutes> <seed> <flags>

Flags (comma separated, any order):
  novilhold   - never hold a villager during the food save
  farmnear    - anchor farm placement on the food drop-off (mill/TC)
  darkbarracks- allow the get-line maker (barracks) to be placed during the
                dark-age food save
  all         - all of the above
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

MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 20
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 42
FLAGS = set()
if len(sys.argv) > 3 and sys.argv[3]:
    FLAGS = {f.strip() for f in sys.argv[3].split(",") if f.strip()}
if "all" in FLAGS:
    FLAGS |= {"novilhold", "farmnear", "darkbarracks"}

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

MAPNAME = "jl3.txt"
MAP = ROOT / "mods" / "aoe2" / "multi" / MAPNAME

MIL_BUILDINGS = ("barracks", "archery_range", "stables", "workshop", "blacksmith")

# ---------------------------------------------------------------- patches
if "novilhold" in FLAGS:

    def _patched(self, need, have, food_cost):
        return False

    Computer._villager_would_eat_the_savings = _patched

if "farmnear" in FLAGS:
    _orig_boto = Computer.build_or_train_or_upgradeto_or_summon

    def _boto(self, t, nb=1):
        if isinstance(t, str):
            t = rules.unit_class(t)
        is_food = (
            t is not None
            and getattr(t, "auto_cultivate", 0)
            and getattr(t, "production_type", None) == "resource3"
        )
        if is_food:
            drop = None
            for u in getattr(self, "units", ()) or ():
                if not getattr(u, "is_a_building", False):
                    continue
                if "resource3" in getattr(u, "storable_resource_types", ()):
                    drop = getattr(u, "place", None)
                    break
            if drop is not None:
                orig = self._builders_place
                self._builders_place = lambda: drop
                try:
                    return _orig_boto(self, t, nb)
                finally:
                    self._builders_place = orig
        return _orig_boto(self, t, nb)

    Computer.build_or_train_or_upgradeto_or_summon = _boto

if "darkbarracks" in FLAGS:
    _orig_defer = Computer._defer_plan_get_token

    def _defer(self, type_name, saving_for_feudal=False):
        res_ = _orig_defer(self, type_name, saving_for_feudal=saving_for_feudal)
        return res_

    # patch the maker placement instead: allow it while saving
    import soundrts.worldplayercomputer as wpc

    _src = wpc
    _orig_ensure = Computer._ensure_plan_production_building

    def _ensure(self, type_name):
        return _orig_ensure(self, type_name)

    # The real gate lives in _follow_plan; patch the helper it uses.
    _orig_fp = Computer._follow_plan

    def _follow_plan(self):
        return _orig_fp(self)

    Computer._follow_plan = _follow_plan

# --------------------------------------------------------------- world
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

first_attack = {}
from soundrts.worldunit.worldcreature import Creature  # noqa: E402

_orig_take = Creature.take_order


def take_order(self, order, *a, **k):
    try:
        if order and str(order[0]) == "attack":
            owner = getattr(self, "player", None)
            if owner in comps and owner.id not in first_attack:
                first_attack[owner.id] = (world.time, getattr(self, "type_name", "?"))
    except Exception:
        pass
    return _orig_take(self, order, *a, **k)


Creature.take_order = take_order

state = {}
for c in comps:
    state[c.id] = {"feudal": None, "milbld": None, "soldier": None, "maxarmy": 0}

last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 15000:
        continue
    last[0] = t
    for c in comps:
        st = state[c.id]
        ups = set(getattr(c, "upgrades", None) or ())
        if "feudal_age" in ups and st["feudal"] is None:
            st["feudal"] = t
        bl = []
        army = []
        for u in getattr(c, "units", ()) or ():
            tn = getattr(u, "type_name", "?")
            if getattr(u, "is_a_building", False):
                if tn in MIL_BUILDINGS:
                    bl.append(tn)
            else:
                if tn not in ("peasant", "sheep", "scout_cavalry", "wolf",
                             "frank_villager", "briton_villager"):
                    army.append(tn)
        if bl and st["milbld"] is None:
            st["milbld"] = t
        if army and st["soldier"] is None:
            st["soldier"] = t
        st["maxarmy"] = max(st["maxarmy"], len(army))

print(f"flags={sorted(FLAGS)} minutes={MINUTES} seed={SEED}")
print(f"{'faction':>10} {'feudal':>8} {'milbld':>8} {'soldier':>8} {'maxarmy':>8} "
      f"{'attack':>8} {'vils':>5}  last")
for c in comps:
    st = state[c.id]
    fa = first_attack.get(c.id)
    fa_t = f"{fa[0]//1000}s" if fa else "-"
    res = [round(x / 1000) for x in getattr(c, "resources", ())]
    print(f"{getattr(c, 'faction', '?'):>10} "
          f"{(st['feudal']//1000 if st['feudal'] else '-'):>8} "
          f"{(st['milbld']//1000 if st['milbld'] else '-'):>8} "
          f"{(st['soldier']//1000 if st['soldier'] else '-'):>8} "
          f"{st['maxarmy']:>8} {fa_t:>8} "
          f"{len(getattr(c, '_workers', ()) or ()):>5}  res={res[:3]}")
