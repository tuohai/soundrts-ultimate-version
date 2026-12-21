import os, sys, logging, warnings
os.environ.setdefault("SDL_VIDEODRIVER","dummy"); os.environ.setdefault("SDL_AUDIODRIVER","dummy")
sys.argv=[sys.argv[0]]; warnings.simplefilter("ignore"); logging.disable(logging.WARNING)
from soundrts import config
from soundrts.lib.resource import res
config.mods="aoe2"; res.set_mods("aoe2"); res.load_rules_and_ai()
from soundrts.worldplayercomputer import Computer
from soundrts.definitions import get_ai
from soundrts.lib.nofloat import to_int
ai = Computer.__new__(Computer)
ai.world = type("W",(),{"turn":0,"time":0})()
ai.faction="franks"; ai.upgrades=["dark_age"]; ai.units=[]; ai._workers=[]
ai._plan = list(get_ai("franks_intermediate"))
ai._line_nb=0
ai._type_discovery_cache=None
ai.perception=set(); ai.memory=set(); ai._gathered_deposits={}
ai.resources=[to_int("150"),to_int("40"),to_int("100"),0]
for fn in ("_wood_below_pending_building","_need_wood_for_age_up_farms","_cultivate_missing_wood","_plan_expensive_wood_reserve","_owned_trainer_wood_need","_wood_crew_is_needed"):
    try:
        f=getattr(ai,fn)
        print(fn, f() if fn!="_plan_expensive_wood_reserve" else f(ignore_age_defer=True))
    except Exception as e:
        print(fn, "EXC", type(e).__name__, e)
print("plan:", ai._plan[:12])
