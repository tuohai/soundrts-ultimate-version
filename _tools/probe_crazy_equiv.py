"""crazyMod: does the equivalent() mapping hide the pure-defense types?"""
from __future__ import annotations

import os
import sys
import warnings
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

saved = sys.argv
sys.argv = [saved[0] if saved else "probe"]
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    from soundrts import config
    from soundrts.definitions import rules
    from soundrts.lib.resource import res
sys.argv = saved

config.mods = "crazyMod9beta10"
res.set_mods("crazyMod9beta10")
res.load_rules_and_ai()

for name in ("tour_laser", "tour_radar", "tour_magnetique", "tireur_magnetique",
             "canon_magnetique", "capteur_mobile", "vaisseau_laser", "drone",
             "canon_plasma", "tireur_laser"):
    cls = rules.unit_class(name)
    if cls is None:
        print(f"  {name}: NO CLASS")
        continue
    print(f"  {name}: is_building={rules.class_rules_attr(cls,'is_a_building',False)} "
          f"can_train={rules.class_rules_attr(cls,'can_train',())} "
          f"can_research={rules.class_rules_attr(cls,'can_research',())} "
          f"can_upgrade_to={rules.class_rules_attr(cls,'can_upgrade_to',())} "
          f"cost={getattr(cls,'cost',None)}")
