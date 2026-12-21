# -*- coding: utf-8 -*-
"""Realistic Alfonso escort test: the player's army sieges b5.

The player's army (spawned by winning the tournament) walks to Alfonso's
castle at b5 and attacks it.  Alfonso stands right next to his own castle.
Question: does Alfonso survive the siege, and can he then be walked to
Sancho at g2?

This reproduces what a real player does -- the army fights the castle,
Alfonso is standing among the defenders.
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

    def find_alfonso():
        for p in world.players:
            for u in p.units:
                if u.type_name == "npc_alfonso":
                    return u, p
        return None, None

    alfonso, ap = find_alfonso()
    print("Alfonso", alfonso.id, "at", alfonso.place.name, "hp", alfonso.hp)

    # Give the player Sancho's army (as the tournament trigger does), so
    # there is a real army to siege with.
    pl.lang_add_units(["g2", "4", "peasant", "6", "long_swordsman",
                       "4", "aoe_knight", "2", "aoe_archer"])
    for _ in range(5):
        world.update()

    army = [u for u in pl.units if u.type_name != "npc_cid"]
    print("player army:", len(army), "units")

    # Order the whole army to attack the castle at b5 == 1,4
    target = world.grid["1,4"]
    for u in army:
        u.take_order(("go", target.id))
    for _ in range(400):
        world.update()

    # Now order them to attack (only units that can see the castle)
    for u in army:
        try:
            u.take_order(("attack", target.id))
        except Exception as exc:
            print("attack order failed for", u.type_name, exc)
    print("--- sieging b5 ---")
    for i in range(4000):
        world.update()
        a, p = find_alfonso()
        if a is None:
            print("!!! Alfonso DIED at tick", i)
            break
        if a.hp <= 0:
            print("!!! Alfonso hp <= 0 at tick", i)
            break
        # castle gone?
        castle = [u for pp in world.players[1:] for u in pp.units
                  if u.type_name == "aoe_castle" and u.place.name == "1,4"]
        if not castle:
            print("castle destroyed at tick", i)
            break
    a, p = find_alfonso()
    if a is None:
        print("!!! Alfonso is gone from the world")
        return
    print("Alfonso hp", a.hp, "at", a.place.name if a.place else None,
          "player is player1:", p is pl)

    if p is not pl:
        print("!!! Alfonso was not handed over")
        return

    # Escort him to g2
    a.take_order(("go", world.grid["6,1"].id))
    for i in range(2000):
        world.update()
        if a.hp <= 0:
            print("!!! Alfonso DIED during the escort at tick", i)
            break
        if a.place and a.place.name == "6,1":
            print("Alfonso reached g2 at tick", i)
            break
    print("final: hp", a.hp, "at", a.place.name if a.place else None)
    print("player units:", sorted(u.type_name for u in pl.units))


if __name__ == "__main__":
    main()
