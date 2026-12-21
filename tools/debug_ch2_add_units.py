"""Headless runner for Joan of Arc ch. 2.

Loads mods/aoe2/single/Joan of Arc/2.txt, spawns the single human
client at a1, then drives npc_joan to e2 to fire the
"(or (has_entered e2 npc_joan) (has_entered e3 npc_joan))" trigger.

After Joan reaches e2 we dump the unit roster of every player so
we can see who the freshly added (add_units e2 8 aoe_knight 12 aoe_archer
4 trade_cart) units belong to and whether they were added at all.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

# Mirror bench_ms500 / bench_headless: dummy SDL, no chatter.
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from soundrts import config  # noqa: E402
config.debug_mode = 0
config.mods = "aoe2"

from soundrts.lib import log as _log  # noqa: E402
for _n in ("warning", "info", "debug", "error", "exception"):
    setattr(_log, _n, lambda *a, **k: None)

from soundrts.lib.resource import res  # noqa: E402
# Apply the Joan of Arc campaign so its mod rules (npc_joan,
# npc_d_alencon, npc_cathedral, npc_baudricourt, npc_dauphin,
# holy_letter, paris_key, joan_relic) are loaded into ``rules``.
res.set_mods("aoe2")
res.apply_campaign_resources("Joan of Arc")

from soundrts.mapfile import Map  # noqa: E402
from soundrts.world import World  # noqa: E402
from soundrts.worldclient import DummyClient  # noqa: E402
from soundrts.worldplayerbase.triggers import unpack_trigger, TriggersMixin, should_fire_repeat  # noqa: E402

# Patch my_eval to catch exceptions in lang_* calls
_orig_my_eval = TriggersMixin.my_eval
def _patched_my_eval(self, l):
    if not l or not isinstance(l, (list, tuple)):
        return False
    method_name = "lang_" + l[0]
    if hasattr(self, method_name):
        method = getattr(self, method_name)
        try:
            return method(l[1:])  # same as original
        except Exception as e:
            print(f"[PATCH my_eval] {method_name} raised: {e!r}")
            raise
    return False
TriggersMixin.my_eval = _patched_my_eval

# Monkey-patch lang_add_units to print what player is being used
_orig_lang_add_units = TriggersMixin.lang_add_units
def _patched_lang_add_units(self, items, target=None, decay=0,
                             from_corpse=False, corpses=None, notify=True):
    player_name = getattr(self, "name", "?")
    pl_alliance = getattr(getattr(self, "client", None), "alliance", "?")
    # Count units before
    before = len(self.units)
    print(f"[PATCH lang_add_units] player={player_name!r} id={id(self)} "
          f"alliance={pl_alliance} items={items!r} units_before={before}")
    try:
        result = _orig_lang_add_units(self, items, target, decay, from_corpse,
                                  corpses, notify)
    except Exception as e:
        print(f"[PATCH lang_add_units] RAISED: {e!r}")
        raise
    after = len(self.units)
    print(f"[PATCH lang_add_units] units_after={after} delta={after-before}")
    return result
TriggersMixin.lang_add_units = _patched_lang_add_units

# Make cut_scene a no-op in headless mode so add_units can run
_orig_lang_cut_scene = TriggersMixin.lang_cut_scene
def _patched_lang_cut_scene(self, args):
    print(f"[PATCH lang_cut_scene] skipping cut_scene {args!r}")
    return True
TriggersMixin.lang_cut_scene = _patched_lang_cut_scene

# Also patch run_triggers to print when a trigger fires
_orig_run_triggers = TriggersMixin.run_triggers
def _patched_run_triggers(self):
    if not getattr(self, "is_playing", False):
        return
    now_ms = getattr(getattr(self, "world", None), "time", 0) or 0
    for t in self.triggers[:]:
        condition, action, meta = unpack_trigger(t)
        if condition is None:
            continue
        cond_now = bool(self.my_eval(condition))
        if meta and meta.get("repeat"):
            if should_fire_repeat(meta, cond_now, now_ms):
                print(f"[PATCH run_triggers] REPEAT fire: {condition!r}")
                self.my_eval(action)
                if not self.is_playing:
                    break
            continue
        if cond_now:
            print(f"[PATCH run_triggers] FIRE: {condition!r} -> action={action!r}")
            self.my_eval(action)
            if not self.is_playing:
                break
            else:
                self.triggers.remove(t)
                self._eventually_reschedule(t)
TriggersMixin.run_triggers = _patched_run_triggers

JOAN = ROOT / "mods" / "aoe2" / "single" / "Joan of Arc" / "2.txt"


def _square_xy(square):
    """Return (col, row) 0-based for a world square."""
    n = square.name if hasattr(square, "name") else None
    if isinstance(n, str) and "," in n:
        a, b = n.split(",")
        return int(a), int(b)
    return getattr(square, "x", -1), getattr(square, "y", -1)


def _main():
    # Single human client.  Same faction defaults as 2.txt
    # (``default_faction franks``).
    human_client = DummyClient("aggressive")
    human_client.faction = "franks"
    human_client.alliance = "1"
    clients = [human_client]

    world = World([], 12345)
    world.load_and_build_map(Map(str(JOAN)))
    world.populate_map(clients, equivalents=False)

    print(f"[ch2] n_squares={getattr(world, 'n_squares', '?')} "
          f"grid={getattr(world, 'ncols', '?')}x{getattr(world, 'nlines', '?')}")

    # player1 = world.players[0] (first client)
    player1 = world.players[0]
    print(f"\n[ch2] player1 at start ({len(player1.units)} units):")
    by_type = {}
    for u in player1.units:
        tn = getattr(u, "type_name", u.__class__.__name__)
        by_type[tn] = by_type.get(tn, 0) + 1
    for tn, n in sorted(by_type.items()):
        print(f"  {tn}: {n}")

    # Find Joan
    joan = next((u for u in player1.units
                  if getattr(u, "type_name", "") == "npc_joan"), None)
    if joan is None:
        print("[ch2] ERROR: no npc_joan found in player1 units")
        return 1

    # Find e2 square (col 5, row 2 -> 0-based 4,1)
    e2 = world.grid.get("4,1") or world.grid.get((4, 1))
    if e2 is None:
        print("[ch2] ERROR: no e2 square (4,1) in world.grid")
        return 1
    print(f"\n[ch2] npc_joan at {_square_xy(joan.place)}, e2={_square_xy(e2)}")

    # Teleport Joan to e2 using move_to (properly updates place.objects)
    joan.move_to(e2, e2.x, e2.y)
    print(f"[ch2] after move_to: joan.place={_square_xy(joan.place)} "
          f"same={joan.place is e2}")

    # Run world updates; drain command queue after each tick.
    cq = world._command_queue
    p = player1  # shorthand

    for tick in range(50):
        # Drain command queue first (triggers push commands here)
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
                print(f"[ch2] cq order raised: {e!r}")
        try:
            world.update()
        except Exception as e:
            print(f"[ch2] world.update() raised on tick {tick}: {e!r}")
            break

        if tick in (3, 4, 5, 9, 19, 29, 49):
            archer_count = sum(1 for u in p.units
                               if getattr(u, "type_name", "") == "aoe_archer")
            knight_count = sum(1 for u in p.units
                               if getattr(u, "type_name", "") == "aoe_knight")
            tc_count = sum(1 for u in p.units
                           if getattr(u, "type_name", "") == "trade_cart")
            n_triggers = len(getattr(p, "triggers", []) or [])
            # has_entered e2 eval
            ev = p.my_eval(["has_entered", "e2", "npc_joan"])
            print(f"[ch2] tick {tick:2d} time={world.time:6d} "
                  f"archer={archer_count} knight={knight_count} "
                  f"trade_cart={tc_count} triggers={n_triggers} "
                  f"has_entered_e2={ev}")

    # Final dump
    print(f"\n[ch2] FINAL after 50 ticks:")
    by_type = {}
    for u in p.units:
        tn = getattr(u, "type_name", u.__class__.__name__)
        by_type[tn] = by_type.get(tn, 0) + 1
    for tn, n in sorted(by_type.items()):
        print(f"  {tn}: {n}")

    # Where are the newly added units (aoe_archer on player1)?
    archers = [u for u in p.units
               if getattr(u, "type_name", "") == "aoe_archer"]
    if archers:
        print(f"\n[ch2] aoe_archer samples (first 3):")
        for u in archers[:3]:
            xy = _square_xy(u.place) if getattr(u, "place", None) else (-1, -1)
            pl = getattr(u, "player", None)
            print(f"  aoe_archer @ {xy} player={getattr(pl,'name','?')} "
                  f"alliance={getattr(getattr(pl,'client',None),'alliance',None)}")
    else:
        print(f"\n[ch2] NO aoe_archer on player1 after 50 ticks!")

    # Check other players for archer units (did they go to computer1?)
    for i, pl in enumerate(world.players):
        arch = sum(1 for u in pl.units if getattr(u, "type_name", "") == "aoe_archer")
        if arch:
            print(f"[ch2] player[{i}] has {arch} aoe_archer units!")
            for u in pl.units:
                if getattr(u, "type_name", "") == "aoe_archer":
                    xy = _square_xy(u.place) if getattr(u, "place", None) else (-1, -1)
                    pl2 = getattr(u, "player", None)
                    print(f"  aoe_archer @ {xy} player={getattr(pl2,'name','?')} "
                          f"alliance={getattr(getattr(pl2,'client',None),'alliance',None)}")

    # === Movement test: can newly-added archer move? ===
    archers = [u for u in p.units
               if getattr(u, "type_name", "") == "aoe_archer"]
    if archers:
        test_archer = archers[0]
        print(f"\n[ch2] MOVEMENT TEST on archer @ {_square_xy(test_archer.place)}")
        print(f"   archer.ai_mode = {getattr(test_archer, 'ai_mode', '?')}")
        print(f"   archer.orders = {getattr(test_archer, 'orders', [])}")
        print(f"   archer.is_moving = {getattr(test_archer, 'is_moving', '?')}")
        print(f"   archer.player = {getattr(test_archer.player, 'name', '?') if test_archer.player else '?'}")
        # Try to give a move order to f3 (4,2) which is an adjacent
        # land square of e2
        target_sq = world.grid.get("4,2") or world.grid.get((4, 2))
        if target_sq:
            from soundrts.worldorders.base import Order
            order = Order(test_archer, [target_sq])
            test_archer.orders.append(order)
            print(f"   issued go order to f3 ({_square_xy(target_sq)})")
            # Now tick and see if it moves
            for tick in range(20):
                while not cq.empty():
                    try:
                        _, o = cq.get_nowait()
                        o()
                    except Exception:
                        break
                world.update()
                new_xy = _square_xy(test_archer.place) if test_archer.place else None
                if tick in (0, 5, 10, 19):
                    print(f"   tick+{tick}: archer @ {new_xy} "
                          f"is_moving={getattr(test_archer, 'is_moving', '?')} "
                          f"orders={len(getattr(test_archer, 'orders', []))}")

    return 0


if __name__ == "__main__":
    sys.exit(_main())
