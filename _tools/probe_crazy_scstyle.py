"""crazyMod: can an AI unit be given an imperative attack order on an
invisible building that is NOT currently in perception?

This is the StarCraft-style approach: bind the attack to the unit handle
(here: the building id) instead of requiring live line of sight.
"""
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

MAP = ROOT / "mods" / "crazyMod9beta10" / "multi" / "z5.txt"
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 20
SEED = int(sys.argv[2]) if len(sys.argv) else 42

world = World([], SEED)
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
zerg = next(c for c in comps if c.faction == "vermine")

INVISIBLE = ("couveuse", "pouponniere", "termitiere", "laboratoire_larvaire",
             "fertiliseur_transgenetique")

done = False
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if done:
        continue
    notes = robot._hidden_building_notes_alive()
    if not notes:
        continue
    B = notes[0]
    # Pick a combat unit with weapons.
    fighter = None
    for u in robot.units:
        if getattr(u, "is_a_building", False):
            continue
        if getattr(u, "mdg", 0) or getattr(u, "rdg", 0):
            fighter = u
            break
    if fighter is None:
        continue
    done = True
    print(f"t={t/1000:.0f}s building={B.type_name} id={B.id} "
          f"inPerception={B in robot.perception}")
    print(f"  fighter={fighter.type_name} id={fighter.id} "
          f"mdg={fighter.mdg} rdg={fighter.rdg}")
    # 1) Can the player resolve the invisible building by id?
    resolved = robot.get_object_by_id(B.id)
    print(f"  get_object_by_id({B.id}) -> {resolved!r} "
          f"(is same object: {resolved is B})")
    # 2) Give the fighter an imperative attack order on it.
    fighter.take_order(["attack", B.id], imperative=True)
    o = fighter.orders[0] if fighter.orders else None
    print(f"  order keyword={getattr(o, 'keyword', None)} "
          f"impossible={getattr(o, 'is_impossible', None)} "
          f"imperative={getattr(o, 'is_imperative', None)} "
          f"target={getattr(o, 'target', None)!r}")
    # 3) Does can_attack pass?
    if o is not None and getattr(o, "target", None) is not None:
        print(f"  can_attack(target) = {fighter.can_attack(o.target)}")
    # 4) Is the building in memory / detected?
    print(f"  inMemory={B in robot.memory} "
          f"inDetected={B in robot.detected_units}")
