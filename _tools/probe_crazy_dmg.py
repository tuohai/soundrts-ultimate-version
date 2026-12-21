"""crazyMod: does the handle-bound attack actually DAMAGE the invisible
hatchery once the unit is in range?

This isolates the combat path from the AI's army-strength problem.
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
zerg = world.players[0]

# Find the couveuse and a robotique ranged unit.
hatch = next(u for u in zerg.units if u.type_name == "couveuse")
print(f"hatchery id={hatch.id} hp={hatch.hp} place={hatch.place.id} "
      f"invisible={hatch.is_invisible}")

# Reveal it the SC way: put it in the robot's revealed set.
robot.revealed_units.add(hatch)
print(f"after reveal: get_object_by_id -> {robot.get_object_by_id(hatch.id) is hatch}")

# Pick a robotique ranged attacker.
attacker = None
for u in robot.units:
    if getattr(u, "is_a_building", False):
        continue
    if getattr(u, "rdg", 0) or getattr(u, "mdg", 0):
        attacker = u
        break
print(f"attacker: {attacker.type_name} id={attacker.id} "
      f"mdg={attacker.mdg} rdg={attacker.rdg} "
      f"rdg_range={getattr(attacker,'rdg_range',0)} place={attacker.place.id}")

# Move the attacker right next to the hatchery (simulating arrival).
hatch.place.objects  # ensure list
# Put the attacker in the hatchery's square.
attacker.place = hatch.place
attacker.x = hatch.x + 100
attacker.y = hatch.y + 100
attacker.cancel_all_orders()
attacker.take_order(["attack", hatch.id], imperative=True)
o = attacker.orders[0]
print(f"order kw={getattr(o,'keyword',None)} impossible={getattr(o,'is_impossible',None)} "
      f"target_is_hatch={getattr(o,'target',None) is hatch}")
print(f"can_attack={attacker.can_attack(hatch)} "
      f"near_aim={attacker._near_enough_to_aim(hatch)}")
print(f"  melee_range={attacker.in_melee_range(hatch)} "
      f"ranged_range={attacker.in_ranged_range(hatch)}")
print(f"  dist={((attacker.x-hatch.x)**2+(attacker.y-hatch.y)**2)**0.5:.0f} "
      f"radius={attacker.radius} target_radius={hatch.radius} "
      f"eff_mdg_range={attacker.get_effective_mdg_range(hatch)}")
print(f"  mdg={attacker.mdg} rdg={attacker.rdg} "
      f"mdg_range={getattr(attacker,'mdg_range',None)}")
print(f"  attacker.hp={attacker.hp} target.hp={hatch.hp} "
      f"auto_switch={attacker._should_auto_switch_weapon()} "
      f"weapons={getattr(attacker,'weapons',None)} "
      f"manual={attacker._should_respect_manual_weapon_choice()}")
print(f"  forced={attacker._player_ordered_attack_on(hatch)} "
      f"is_an_enemy={attacker.is_an_enemy(hatch)} "
      f"orders0={getattr(attacker.orders[0],'keyword',None)} "
      f"orders0target_is_hatch={getattr(attacker.orders[0],'target',None) is hatch} "
      f"norders={len(attacker.orders)}")
print(f"  hatch in perception={hatch in robot.perception} "
      f"in memory={hatch in robot.memory} "
      f"place in neighbors={hatch.place in attacker.place.neighbors}")
print(f"  can_attack_if_in_range={attacker.can_attack_if_in_range(hatch)}")
print(f"  _near_enough_to_aim={attacker._near_enough_to_aim(hatch)}")
print(f"  same_place={attacker.place is hatch.place} "
      f"speed={attacker.speed} mdg_range={attacker.mdg_range} "
      f"rdg_range={attacker.rdg_range}")
print(f"  melee_dmg_vs={attacker._get_melee_damage_vs(hatch)} "
      f"ranged_dmg_vs={attacker._get_ranged_damage_vs(hatch)}")
for wn in (getattr(attacker, "weapons", None) or ()):
    w = attacker._weapon_instances.get(wn)
    print(f"    weapon {wn}: can_attack_target="
          f"{attacker._can_weapon_attack_target(w, hatch) if w else None}")

hp0 = hatch.hp
for _ in range(int(30 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    if hatch.hp < hp0:
        break
print(f"hatchery hp: {hp0} -> {hatch.hp}  (damage={hp0 - hatch.hp})")
