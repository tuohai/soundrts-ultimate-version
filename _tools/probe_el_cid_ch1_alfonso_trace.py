# -*- coding: utf-8 -*-
"""Trace exactly how npc_alfonso takes damage during the siege of b5."""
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

from soundrts.worldunit.worldcreature import Creature

_orig_aim = Creature.aim
_orig_receive_hit = Creature.receive_hit


def patched_aim(self, target):
    if getattr(self, "player", None) is not None and getattr(self, "player", None).is_human:
        if getattr(target, "type_name", None) in ("npc_alfonso", "aoe_castle"):
            print("  AIM: %s(%s) -> %s(%s)" % (
                self.type_name, self.id, target.type_name, target.id))
    return _orig_aim(self, target)


def patched_receive_hit(self, damage, attacker, *a, **kw):
    if self.type_name == "npc_alfonso":
        print("  HIT on Alfonso: dmg=%s attacker=%s(%s) is_melee=%s" % (
            damage,
            attacker.type_name if attacker is not None else None,
            attacker.id if attacker is not None else None,
            kw.get("is_melee")))
    return _orig_receive_hit(self, damage, attacker, *a, **kw)


Creature.aim = patched_aim
Creature.receive_hit = patched_receive_hit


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

    for u in army:
        try:
            u.take_order(("attack", target.id))
        except Exception:
            pass
    print("--- siege ---")
    for i in range(200):
        world.update()
        a, p = find_alfonso()
        if a is None:
            print("Alfonso gone at tick", i)
            break
    print("done")


if __name__ == "__main__":
    main()
