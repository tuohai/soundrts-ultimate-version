import os

os.environ["SDL_VIDEODRIVER"] = "dummy"
from soundrts.lib.resource import res

res.set_mods("")
res.load_rules_and_ai()
from soundrts.definitions import rules

names = (
    "darkarcher", "dragon", "dragonslair", "guardtower", "cannontower",
    "boat", "destroyer", "shipyard", "catapult", "mage", "flyingmachine",
    "footman", "archer", "knight", "priest", "new_flyingmachine",
    "stables", "workshop", "barracks", "lumbermill", "mill",
)
for n in names:
    c = rules.unit_class(n)
    if c is None:
        print(f"{n:20} MISSING")
        continue
    print(f"{n:20} class={rules.get(n, 'class')} req={getattr(c, 'requirements', ())}")
