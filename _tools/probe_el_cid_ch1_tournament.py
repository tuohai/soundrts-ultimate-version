# -*- coding: utf-8 -*-
"""Deeper probe of the El Cid ch.1 tournament.

Checks:
  * whether the objective triggers fire at all (tick the world),
  * ``player.allied`` (the has_killed contributors),
  * whether El Cid can be ordered to move (speed 0),
  * whether the champion's swordsman can be killed by the player.
"""
from __future__ import annotations

import os
import sys
import warnings
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

saved = sys.argv
sys.argv = [saved[0] if saved else "probe"]
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    from soundrts import config
    from soundrts.definitions import rules
    from soundrts.lib.resource import res
    from soundrts.world import World
    from soundrts.worldclient import DirectClient
sys.argv = saved

from soundrts.lib import sound as _sound

_sound.pause_music = lambda *a, **k: None

config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()

CAMP = Path("mods/aoe2/single/El Cid")


def build(chapter: int):
    rules.load(
        res.text("rules", append=True),
        (CAMP / "rules.txt").read_text(encoding="utf-8"),
    )
    world = World([], 42)
    world._parse_map((CAMP / f"{chapter}.txt").read_text(encoding="utf-8"))
    world.square_width = int(world.square_width * 1000)
    world._build_map()
    client = DirectClient("player1", None)
    client.faction = "spanish"
    client.alliance = None
    client.interface = type("I", (), {"queue_srv_event": lambda *a, **k: None})()
    world.populate_map([client], random_starts=False)
    world._update_buckets()
    return world


def main():
    world = build(1)
    pl = world.players[0]

    cid = [u for u in pl.units if u.type_name == "npc_cid"][0]
    print("=== El Cid ===")
    for a in ("speed", "mdg", "mdg_cd", "mdg_bonus", "mdg_range", "mdf",
              "hp", "hp_max", "ai_mode", "counterattack_enabled",
              "agro_on_sight", "sight_range"):
        print("  %-22s = %r" % (a, getattr(cid, a, "<missing>")))

    print()
    print("=== player alliance state ===")
    print("  pl.allied          =", getattr(pl, "allied", None))
    print("  pl.allied_control  =", getattr(pl, "allied_control", None))
    print("  pl.alliance        =", getattr(pl, "alliance", None))
    print("  contributors       =", pl._has_killed_contributors())

    print()
    print("=== tick the world and see the objectives ===")
    for _ in range(5):
        world.update()
    for k, v in sorted(pl.objectives.items()):
        print("  %-20s completed=%r" % (k, getattr(v, "completed", None)))

    print()
    print("=== the champion's swordsman ===")
    champ = None
    for p in world.players[1:]:
        for u in p.units:
            if u.type_name == "two_handed_swordsman":
                champ = u
                break
    print("  found:", champ)
    if champ is not None:
        print("  place=%s hp=%s speed=%s mdg=%s" % (
            champ.place.name, champ.hp, champ.speed, champ.mdg))
        print("  is_an_enemy(cid)?", champ.is_an_enemy(cid))
        print("  cid.is_an_enemy(champ)?", cid.is_an_enemy(champ))

    print()
    print("=== can El Cid move? (order a move to d3) ===")
    target = world.grid["3,2"]
    try:
        cid.move_to(target, target.x + 100, target.y + 100)
        print("  move_to accepted")
    except Exception as exc:
        print("  move_to raised: %r" % (exc,))
    for _ in range(10):
        world.update()
    print("  El Cid now at", cid.place.name, "x=%.0f y=%.0f" % (cid.x, cid.y))

    print()
    print("=== simulate the player killing the champion's swordsman ===")
    if champ is not None:
        pl._killed_unit_types = getattr(pl, "_killed_unit_types", set())
        pl._killed_unit_types.add("two_handed_swordsman")
        pl._killed_unit_counts = getattr(pl, "_killed_unit_counts", {})
        pl._killed_unit_counts["two_handed_swordsman"] = 1
        pl._killed_enemy_unit_counts = getattr(
            pl, "_killed_enemy_unit_counts", {})
        pl._killed_enemy_unit_counts["two_handed_swordsman"] = 1
        print("  has_killed(1 two_handed_swordsman) ->",
              pl.lang_has_killed(["1", "two_handed_swordsman"]))
        for _ in range(5):
            world.update()
        for k, v in sorted(pl.objectives.items()):
            print("  %-20s completed=%r" % (k, getattr(v, "completed", None)))
        print("  player units now:",
              sorted(u.type_name for u in pl.units))


if __name__ == "__main__":
    main()
