"""Can the robot AI produce a mobile detector, and what does rules expose?"""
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
    from soundrts.definitions import VIRTUAL_TIME_INTERVAL
    from soundrts.lib.nofloat import PRECISION as P
    from soundrts.lib.resource import res
    from soundrts.world import World
    from soundrts.worldclient import DummyClient
    from soundrts.worldplayercomputer import Computer
sys.argv = saved

config.mods = "crazyMod9beta10"
res.set_mods("crazyMod9beta10")
res.load_rules_and_ai()

from soundrts.definitions import rules

print("rules attributes with 'unit':")
print("  " + ", ".join(sorted(a for a in dir(rules) if "unit" in a.lower()))[:2000])
print()
print("has unit_classes?", hasattr(rules, "unit_classes"))
for attr in ("unit_classes", "classes", "units"):
    if hasattr(rules, attr):
        v = getattr(rules, attr)
        try:
            print(f"  {attr}: len={len(v)} sample={list(v)[:5]}")
        except TypeError:
            print(f"  {attr}: {v}")
print()
print("makers of capteur_mobile:", rules.get_makers("capteur_mobile"))
print("makers of drone:", rules.get_makers("drone"))
print("makers of tour_radar:", rules.get_makers("tour_radar"))

MAP = ROOT / "mods" / "crazyMod9beta10" / "multi" / "z5.txt"
world = World([], 42)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * P)
world._build_map()
clients = []
for i, fac in enumerate(["vermine", "robotique"], start=1):
    c = DummyClient("intermediate")
    c.faction = fac
    c.alliance = str(i)
    clients.append(c)
world.populate_map(clients, random_starts=False, equivalents=True)
comps = [
    p for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]
robot = next(c for c in comps if c.faction == "robotique")

for _ in range(int(15 * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    if any(u.type_name == "modulateur_de_signal" for u in robot.units):
        print()
        print(f"t={world.time/1000:.0f}s")
        print("  nb(capteur_mobile)      =", robot.nb("capteur_mobile"))
        print("  future_nb(capteur_mobile)=", robot.future_nb("capteur_mobile"))
        print("  nb(drone)                =", robot.nb("drone"))
        print("  future_nb(drone)          =", robot.future_nb("drone"))
        print("  nb(usine_robotique)      =", robot.nb("usine_robotique"))
        print("  nb(modulateur_de_signal) =", robot.nb("modulateur_de_signal"))
        print("  nb(extracteur_de_magnesite) =", robot.nb("extracteur_de_magnesite"))
        print("  nb(ordinateur)           =", robot.nb("ordinateur"))
        print("  nb(calculateur)          =", robot.nb("calculateur"))
        break
