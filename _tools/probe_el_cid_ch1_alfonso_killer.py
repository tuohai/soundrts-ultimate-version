# -*- coding: utf-8 -*-
"""Who kills Alfonso during the siege of b5?

Instruments receive_hit / die to log every hit on npc_alfonso and who
dealt it.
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

from soundrts.worldunit.worldcreature import Creature

_orig_receive_hit = Creature.receive_hit
HITS = []


def patched(self, damage, attacker, *a, **kw):
    if self.type_name == "npc_alfonso":
        HITS.append(
            (
                round(damage, 1),
                attacker.type_name if attacker is not None else None,
                attacker.id if attacker is not None else None,
                getattr(getattr(attacker, "player", None), "is_a_ai", None),
                self.hp,
            )
        )
    return _orig_receive_hit(self, damage, attacker, *a, **kw)


Creature.receive_hit = patched

_orig_die = Creature.die


def patched_die(self, attacker=None, *a, **kw):
    if self.type_name == "npc_alfonso":
        print("  !!! Alfonso.die() attacker=",
              attacker.type_name if attacker is not None else None,
              getattr(attacker, "id", None))
        print("      last_attacker =",
              getattr(self, "last_attacker", None))
    return _orig_die(self, attacker, *a, **kw)


Creature.die = patched_die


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
    print("Alfonso place objects:",
          [(o.type_name, o.id) for o in alfonso.place.objects])
    print("Alfonso player is computer3?", ap is world.players[3])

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

    print("army positions:", sorted(set(u.place.name for u in army)))
    print("Alfonso place objects now:",
          [(o.type_name, o.id) for o in alfonso.place.objects])

    print("--- siege ticks ---")
    if os.environ.get("ALFONSO_PROTECT"):
        alfonso.is_vulnerable = False
        print("Alfonso is_vulnerable set to False")
    for i in range(60):
        world.update()
        a, p = find_alfonso()
        if a is None:
            print("Alfonso gone at tick", i)
            break
        if i < 5 or HITS:
            print("tick", i, "Alfonso hp", a.hp, "at",
                  a.place.name if a.place else None)
    print("hit log:")
    for h in HITS:
        print("   dmg=%s by=%s(%s) hp_before=%s" % h)


if __name__ == "__main__":
    main()
