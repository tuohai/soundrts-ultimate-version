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

# --- bare stub like test_send_workers_toward_food_reassigns_from_gold ---
ai = Computer.__new__(Computer)
ai.resources = [80, 80, 0]
ai.perception = set()
ai.memory = set()
ai._gathered_deposits = {}
ai.square_is_dangerous = lambda *a, **k: False
ai.units = []
ai._workers = []

for name in ("_age_up_missing_resource_types", "_saving_food_for_age",
             "_age_up_needs_food", "_plan_unit_gold_need", "_resource_low_threshold"):
    try:
        print(name, "->", getattr(ai, name)())
    except Exception as e:
        print(name, "-> EXC", type(e).__name__, e)

print()
# --- _dark_age_ai stub from the pingpong test ---
sys.path.insert(0, str(ROOT))
from soundrts.tests.test_ai_aoe2_jl3_no_wood_food_pingpong import _dark_age_ai
d = _dark_age_ai()
for name in ("_age_up_missing_resource_types", "_saving_food_for_age",
             "_age_up_needs_food", "_plan_unit_gold_need", "_resource_low_threshold",
             "_resource_need_ratio"):
    try:
        print("dark", name, "->", getattr(d, name)())
    except Exception as e:
        print("dark", name, "-> EXC", type(e).__name__, e)
for i in (0, 1, 2):
    try:
        print("dark ratio", i, d._resource_need_ratio(i))
    except Exception as e:
        print("dark ratio", i, "-> EXC", type(e).__name__, e)
