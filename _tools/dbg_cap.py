import os, sys, logging, warnings
from pathlib import Path
from types import SimpleNamespace

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
saved = sys.argv
sys.argv = [saved[0]]
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    from soundrts import config
    from soundrts.definitions import filter_ai_executable_plan, get_ai
    from soundrts.lib.nofloat import to_int
    from soundrts.lib.resource import res
    from soundrts.worldplayercomputer import Computer
    sys.argv = saved
logging.disable(logging.WARNING)
config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()

sys.path.insert(0, str(ROOT / "soundrts" / "tests"))
from soundrts.tests.test_ai_aoe2_jl3_no_wood_food_pingpong import (
    _dark_age_ai, _wood_deposit, _farm_building, _villager,
)

ai = _dark_age_ai()
place = SimpleNamespace(x=0, y=0, id="p1", shortest_path_distance_to=lambda *a, **k: 1)
wood = _wood_deposit(place)
farm = _farm_building(place)
issued = []
on_wood_a = [SimpleNamespace(keyword="gather", target=wood, mode="gather")]
on_wood_b = [SimpleNamespace(keyword="gather", target=wood, mode="go_gather")]
targets = {"wood1": wood, "farm1": farm}
v1 = _villager(place, on_wood_a, issued, 1, targets)
v2 = _villager(place, on_wood_b, issued, 2, targets)
v3 = _villager(place, [], issued, 3, targets)
ai._workers = [v1, v2, v3]
ai.perception = {wood, farm}
ai.units = [farm]
ai._choose_gather_target = lambda worker, resource_indices=None: (
    farm if resource_indices and 2 in resource_indices else wood
)

print("keep_lumberjacks", ai._keep_lumberjacks())
print("wood_below_pending", ai._wood_below_pending_building())
print("need_wood_age_up_farms", ai._need_wood_for_age_up_farms())
print("cultivate_missing_wood", ai._cultivate_missing_wood())
print("reserve", ai._plan_expensive_wood_reserve(ignore_age_defer=True))
print("before_first_expensive_food_age", ai._before_first_expensive_food_age())
print("wood_cap", ai._wood_gather_worker_cap(3))
print("resource_is_reserved(1)", ai._resource_is_reserved(1))
print("resource_is_reserved(0)", ai._resource_is_reserved(0))
