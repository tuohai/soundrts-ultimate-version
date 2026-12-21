# -*- coding: utf-8 -*-
"""End-to-end check of the El Cid ch.1 tournament trial.

Orders El Cid to attack the champion's two_handed_swordsman and ticks
the world until the champion dies, then checks that objective 1
completed and that King Sancho's army arrived.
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
    champ = None
    for p in world.players[1:]:
        for u in p.units:
            if u.type_name == "two_handed_swordsman":
                champ = u
                break
    print("El Cid at", cid.place.name, "speed", cid.speed)
    print("champion at", champ.place.name, "hp", champ.hp)

    before = len(pl.units)
    # Step 1: walk El Cid north to g1 (the tournament ground) so the
    # champion comes into sight -- this is exactly what the player does.
    target = world.grid["6,0"]
    cid.take_order(("go", target.id))
    for _ in range(120):
        world.update()
        if champ in pl.perception:
            break
    print("champion perceived:", champ in pl.perception,
          "| El Cid at", cid.place.name)

    # Step 2: attack the champion.
    cid.take_order(("attack", champ.id))
    print("order target resolved:",
          cid.orders[0].target if cid.orders else None)

    for i in range(3000):
        world.update()
        if champ.hp <= 0:
            print("champion died after %d ticks" % i)
            break
    else:
        print("champion still alive after 3000 ticks")

    print("El Cid hp", cid.hp, "place", cid.place.name)
    for _ in range(10):
        world.update()
    print("player units now: %d (was %d)" % (len(pl.units), before))
    print("unit types:", sorted(u.type_name for u in pl.units))
    print("has_killed(1 two_handed_swordsman) ->",
          pl.lang_has_killed(["1", "two_handed_swordsman"]))


if __name__ == "__main__":
    main()
