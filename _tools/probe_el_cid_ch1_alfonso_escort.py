# -*- coding: utf-8 -*-
"""Reproduce the Alfonso escort failure in El Cid chapter 1.

Steps (as the player does them):
  1. El Cid (mounted) walks to Alfonso's castle at b5.
  2. The player's army destroys the castle (simulated by removing it).
  3. Alfonso is transferred to the player at b5.
  4. The player orders Alfonso to walk east to g2 (Sancho's grounds).

Reports whether Alfonso survives the walk and whether the objective
completes.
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

    # Which player is Alfonso (computer3)?
    alfonso = None
    alfonso_player = None
    for p in world.players[1:]:
        for u in p.units:
            if u.type_name == "npc_alfonso":
                alfonso = u
                alfonso_player = p
    print("Alfonso:", alfonso.id, "at", alfonso.place.name,
          "hp", alfonso.hp, "player", alfonso_player)
    print("Alfonso rules: speed", alfonso.speed, "mdg", alfonso.mdg,
          "rdg", alfonso.rdg, "agro_on_sight",
          getattr(alfonso, "agro_on_sight", None),
          "counterattack", getattr(alfonso, "counterattack_enabled", None),
          "ai_mode", getattr(alfonso, "ai_mode", None))

    # The castle at b5 -- find it and destroy it.  b5 == grid 1,4.
    castle = None
    for p in world.players[1:]:
        for u in p.units:
            if u.type_name == "aoe_castle":
                print("castle:", u.id, "at", u.place.name, "player", p)
                if u.place.name == "1,4":
                    castle = u
    print("target castle:", castle.id if castle else None)

    # Simulate the player destroying the castle: trigger the map's own
    # trigger by killing the castle unit.
    if castle is not None:
        castle.hp = 0
        castle.die(None)
    for _ in range(5):
        world.update()

    # Find Alfonso again (may have been transferred).
    alfonso = None
    for p in world.players:
        for u in p.units:
            if u.type_name == "npc_alfonso":
                alfonso = u
                print("Alfonso now:", u.id, "at", u.place.name,
                      "hp", u.hp, "player", p, "is_player1", p is pl)
    if alfonso is None:
        print("!!! Alfonso is GONE (killed?)")
        return
    if alfonso.player is not pl:
        print("!!! Alfonso was NOT handed over to the player")
        return

    print("--- ordering Alfonso to g2 ---")
    alfonso.take_order(("go", world.grid["6,1"].id))
    for i in range(1500):
        world.update()
        if alfonso.hp <= 0:
            print("!!! Alfonso DIED at tick", i, "at", alfonso.place.name)
            break
        if alfonso.place.name == "6,1":
            print("Alfonso reached g2 at tick", i)
            break
    print("Alfonso hp", alfonso.hp, "at",
          alfonso.place.name if alfonso.place else None)
    print("orders:", alfonso.orders)
    print("player units:", sorted(u.type_name for u in pl.units))


if __name__ == "__main__":
    main()
