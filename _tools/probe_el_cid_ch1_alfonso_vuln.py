# -*- coding: utf-8 -*-
"""Check whether ``is_vulnerable 0`` makes npc_alfonso immune to the siege
and whether he can still be commanded afterwards."""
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
    print("Alfonso is_vulnerable =", alfonso.is_vulnerable)

    # Give the player Sancho's army.
    pl.lang_add_units(["g2", "4", "peasant", "6", "long_swordsman",
                       "4", "aoe_knight", "2", "aoe_archer"])
    for _ in range(5):
        world.update()

    army = [u for u in pl.units if u.type_name != "npc_cid"]
    target = world.grid["1,4"]
    for u in army:
        u.take_order(("go", target.id))
    for _ in range(400):
        world.update()

    print("--- siege (200 ticks) ---")
    for i in range(200):
        world.update()
        a, p = find_alfonso()
        if a is None:
            print("!!! Alfonso DIED at tick", i)
            break
    a, p = find_alfonso()
    if a is None:
        return
    print("Alfonso hp", a.hp, "at", a.place.name if a.place else None,
          "player is player1:", p is pl)

    # Is he visible/selectable to the player?
    print("in player perception:", a in pl.perception)
    print("in player memory:", a in pl.memory if hasattr(pl, "memory") else "n/a")

    if p is not pl:
        print("!!! not handed over")
        return

    # Can he still be ordered?
    a.take_order(("go", world.grid["6,1"].id))
    for i in range(2000):
        world.update()
        if a.hp <= 0:
            print("!!! DIED during escort at tick", i)
            break
        if a.place and a.place.name == "6,1":
            print("Alfonso reached g2 at tick", i)
            break
    print("final hp", a.hp, "at", a.place.name if a.place else None)
    print("player units:", sorted(u.type_name for u in pl.units))


if __name__ == "__main__":
    main()
