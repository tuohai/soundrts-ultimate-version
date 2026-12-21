"""crazyMod: inspect the class hierarchy of the detector types."""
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

for name in ("priest", "capteur_mobile", "drone", "tour_radar", "dragon",
             "tireur_magnetique", "robot", "soldier", "support_unit"):
    cls = rules.unit_class(name)
    if cls is None:
        print(f"{name}: <none>")
        continue
    parents = list(getattr(cls, "expanded_is_a", ()) or ())
    print(f"{name}: is_a_detector={rules.class_rules_attr(cls, 'is_a_detector', 0)} "
          f"plane={rules.class_rules_attr(cls, 'airground_type', 'ground')} "
          f"building={rules.class_rules_attr(cls, 'is_a_building', False)} "
          f"speed={rules.class_rules_attr(cls, 'speed', 0)} "
          f"parents={parents}")
