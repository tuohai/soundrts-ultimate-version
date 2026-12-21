# -*- coding: utf-8 -*-
"""What happens to the surplus champion after the tournament is won?

Kills one Two-Handed Swordsman, then ticks the world for a long time and
reports what the second one does.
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
    print("champions spawned:", len(champs))
    champ = champs[0]

    target = world.grid["6,0"]
    cid.take_order(("go", target.id))
    for _ in range(120):
        world.update()
        if champ in pl.perception:
            break
    cid.take_order(("attack", champ.id))
    for i in range(3000):
        world.update()
        if champ.hp <= 0:
            print("champion died after %d ticks" % i)
            break

    print("champ hps right after:",
          [(c.hp, c.place.name if c.place else None) for c in champs])
    alive = [c for c in champs if c.hp > 0]
    print("alive count:", len(alive))
    if not alive:
        print("both champions died in the same engagement")
        return
    survivor = alive[0]
    print("survivor hp:", survivor.hp, "at", survivor.place.name)
    print("survivor player index:", world.players.index(survivor.player))
    print("player alliance:", pl.alliance,
          "| champion alliance:", survivor.player.alliance)

    # Now let the world run and see whether the survivor hunts El Cid.
    cid_hp = cid.hp
    for i in range(4000):
        world.update()
        if cid.hp < cid_hp:
            print("El Cid took damage at tick %d: %d -> %d" % (i, cid_hp, cid.hp))
            cid_hp = cid.hp
    print("after 4000 ticks:")
    print("  survivor hp", survivor.hp, "at", survivor.place.name)
    print("  survivor orders:", survivor.orders)
    print("  El Cid hp", cid.hp, "at", cid.place.name)
    print("  objective state:", pl.objectives_state)
    print("  player units:", len(pl.units))
    print("  player defeated:", pl.defeated)


if __name__ == "__main__":
    main()
