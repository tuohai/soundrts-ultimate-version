# -*- coding: utf-8 -*-
"""Does the surplus champion keep hunting El Cid after the trial is won?

El Cid kills ONE champion, then is ordered to walk away to the stable
(e4).  The surviving champion is left alone: does it chase El Cid and
can it kill the must-survive hero?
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
    champs = [
        u
        for p in world.players[1:]
        for u in p.units
        if u.type_name == "two_handed_swordsman"
    ]
    champ = champs[0]
    champ_player = champ.player
    print("champion player:", getattr(champ_player, "player_id", champ_player),
          "alliance:", getattr(champ_player, "alliance", None))

    target = world.grid["6,0"]
    cid.take_order(("go", target.id))
    for _ in range(120):
        world.update()
        if champ in pl.perception:
            break
    cid.take_order(("attack", champ.id))

    # Stop the fight after ONE champion dies: run in small steps and as
    # soon as any champion is dead, retreat immediately.
    dead = None
    for i in range(3000):
        world.update()
        if any(c.hp <= 0 for c in champs):
            dead = i
            break
    print("first champion died at tick", dead)
    print("champ hps:", [(c.id, c.hp) for c in champs])

    # Retreat: order El Cid to the stable at e4 == grid 4,3
    survivor = [c for c in champs if c.hp > 0]
    print("survivors:", [(c.id, c.hp) for c in survivor])
    if not survivor:
        print("no survivor -- both died together")
        return
    cid.take_order(("go", world.grid["4,3"].id))

    cid_hp = cid.hp
    for i in range(3000):
        world.update()
        if cid.hp < cid_hp:
            print("tick %d: El Cid damaged %d -> %d" % (i, cid_hp, cid.hp))
            cid_hp = cid.hp
        if cid.hp <= 0:
            print("El Cid DIED at tick", i)
            break
    s = survivor[0]
    print("survivor at", s.place.name if s.place else None,
          "hp", s.hp, "orders", s.orders)
    print("El Cid at", cid.place.name if cid.place else None, "hp", cid.hp)
    print("player defeated:", pl.defeated)
    print("objective 1 complete:",
          1 in (getattr(pl, "completed_objectives", None) or []))


if __name__ == "__main__":
    main()
