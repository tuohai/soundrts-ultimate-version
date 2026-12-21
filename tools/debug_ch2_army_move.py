"""
Headless repro: in Ch 2, after the add_units trigger fires at e2,
verify that a freshly-spawned archer can move to an adjacent square.
Expected result: archer successfully crosses the exit to the adjacent cell.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from soundrts import config
config.debug_mode = 0
config.mods = "aoe2"

from soundrts.lib import log as _log
for _n in ("warning", "info", "debug", "error", "exception"):
    setattr(_log, _n, lambda *a, **k: None)

from soundrts.lib.resource import res
res.set_mods("aoe2")
res.apply_campaign_resources("Joan of Arc")

from soundrts.mapfile import Map
from soundrts.world import World
from soundrts.worldclient import DummyClient
from soundrts.worldplayerbase.triggers import TriggersMixin

# Stub add_objective / cut_scene to no-op (SDL mixer not available in headless)
_orig_add_obj = TriggersMixin.lang_add_objective
TriggersMixin.lang_add_objective = lambda self, args: True
_orig_cs = TriggersMixin.lang_cut_scene
TriggersMixin.lang_cut_scene = lambda self, args: True

# Patch my_eval to swallow exceptions in lang_* calls during trigger fire
_orig_my_eval = TriggersMixin.my_eval
def _patched_my_eval(self, l):
    if not l or not isinstance(l, (list, tuple)):
        return False
    method_name = "lang_" + l[0]
    if not hasattr(self, method_name):
        return False
    try:
        return getattr(self, method_name)(l[1:])
    except Exception:
        return False
TriggersMixin.my_eval = _patched_my_eval

# log add_units
_orig_lu = TriggersMixin.lang_add_units
def _patched_lu(self, items, target=None, decay=0,
                 from_corpse=False, corpses=None, notify=True):
    before = len(self.units)
    r = _orig_lu(self, items, target, decay, from_corpse, corpses, notify)
    after = len(self.units)
    if after != before:
        print(f"  [lang_add_units] player={getattr(self,'name','?')} "
              f"items={items!r} units {before}->{after}")
    return r
TriggersMixin.lang_add_units = _patched_lu

JOAN = ROOT / "mods" / "aoe2" / "single" / "Joan of Arc" / "2.txt"


def setup():
    human_client = DummyClient("aggressive")
    human_client.faction = "franks"
    human_client.alliance = "1"
    clients = [human_client]
    world = World([], 12345)
    world.load_and_build_map(Map(str(JOAN)))
    world.populate_map(clients, equivalents=False)
    return world, world.players[0]


def step(world, n=1, drain_cq=True):
    cq = world._command_queue
    for _ in range(n):
        if drain_cq:
            while not cq.empty():
                try:
                    player, order = cq.get_nowait()
                except Exception:
                    break
                try:
                    if player is None:
                        order()
                    else:
                        player.execute_command(order)
                except Exception as e:
                    print(f"  cq raised: {e!r}")
        try:
            world.update()
        except Exception as e:
            print(f"  world.update() raised: {e!r}")
            raise


def main():
    print("=== HEADLESS CH2 ARMY MOVE TEST ===\n")
    world, p1 = setup()
    print(f"player1 has {len(p1.units)} units at start")

    # Find Joan
    joan = next((u for u in p1.units
                  if getattr(u, "type_name", "") == "npc_joan"), None)
    if not joan:
        print("No Joan!")
        return 1

    e2 = world.grid.get("4,1") or world.grid.get((4, 1))
    print(f"\nJoan at {joan.place}, e2={e2}")
    joan.move_to(e2, e2.x, e2.y)
    print(f"After teleport: Joan at {joan.place}")

    print("\n-- Ticking 60 steps to let triggers fire --")
    step(world, n=60)
    print(f"player1 has {len(p1.units)} units after trigger")

    # Show e2 density
    e2 = world.grid.get("4,1") or world.grid.get((4, 1))
    e2_content = getattr(e2, "content", None) or getattr(e2, "objects", [])
    e2_units = sum(1 for u in e2_content if hasattr(u, "type_name"))
    print(f"e2 has {e2_units} objects")

    # Find an archer in any of the spawn cells
    archer = None
    test_sq = None
    for sq_key in [("4,1"), ("3,1"), ("4,0")]:
        sq = world.grid.get(sq_key)
        if sq is None:
            continue
        for u in p1.units:
            if getattr(u, "type_name", "") == "aoe_archer" and u.place is sq:
                archer = u
                test_sq = sq
                break
        if archer:
            break
    if not archer:
        for u in p1.units:
            if getattr(u, "type_name", "") == "aoe_archer":
                archer = u
                test_sq = archer.place
                break
    if not archer:
        for u in p1.units:
            if getattr(u, "type_name", "") == "aoe_knight":
                archer = u
                test_sq = archer.place
                break

    if not archer:
        print("No archer/knight found.")
        return 2

    print(f"\nTest: {archer.type_name} at {test_sq} "
          f"(hp={archer.hp}, speed={getattr(archer,'speed',None)})")

    # Find exit from current place
    place = archer.place
    exit_target = None
    for e in getattr(place, "exits", []):
        try:
            if e.other_side.place is not place:
                exit_target = e
                break
        except Exception:
            pass
    if not exit_target:
        print(f"No usable exit from {place}")
        return 3

    print(f"Target exit: {exit_target} -> {exit_target.other_side.place}")

    # Issue GoOrder
    from soundrts.worldorders.movement import GoOrder
    print("\n-- Issuing GoOrder --")
    order = GoOrder(archer, [exit_target.id])
    order.immediate_action()
    print(f"  immediate_action: is_impossible={order.is_impossible}")
    if order.is_impossible:
        print("ORDER REJECTED!")
        return 4

    # Step and observe
    start_place = archer.place
    for tick_n in range(1, 31):
        step(world, n=1)
        moved = archer.place != start_place
        if tick_n % 5 == 0 or moved:
            print(f"  [tick {tick_n}] place={archer.place} "
                  f"is_idle={archer.is_idle} orders={len(archer.orders)}")
        if moved:
            print(f"\nSUCCESS! {archer.type_name} crossed from {start_place} "
                  f"to {archer.place} in {tick_n} ticks")
            return 0
        if archer.is_idle and not archer.orders:
            print(f"\nFAILED: Unit became idle after {tick_n} ticks")
            return 5

    print(f"\nFAILED: Still at {archer.place} after 30 ticks")
    return 6


if __name__ == "__main__":
    sys.exit(main())
