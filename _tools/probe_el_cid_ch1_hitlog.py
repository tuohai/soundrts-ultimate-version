# -*- coding: utf-8 -*-
"""Log every hit dealt to the tournament champions.

Monkey-patches receive_hit so we can see whether El Cid's melee attack
hits one champion or both (and whether the second one dies on its own).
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
    if self.type_name == "two_handed_swordsman":
        HITS.append(
            (
                self.id,
                round(damage, 1),
                attacker.type_name if attacker is not None else None,
                attacker.id if attacker is not None else None,
                self.hp,
            )
        )
    return _orig_receive_hit(self, damage, attacker, *a, **kw)


Creature.receive_hit = patched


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
    print("champions:", [(c.id, c.hp) for c in champs])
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
            print("champion A died after %d ticks" % i)
            break
    print("hit log:")
    for h in HITS:
        print(
            "   victim=%s dmg=%s by=%s(%s) hp_before=%s"
            % (h[0], h[1], h[2], h[3], h[4])
        )
    print("champ hps:", [(c.id, c.hp) for c in champs])

    # Stop giving orders. Just let the world run and see what happens.
    print("--- no further player orders ---")
    for i in range(3000):
        world.update()
        if all(c.hp <= 0 for c in champs):
            print("both champions dead at tick %d" % i)
            break
    print("champ hps after idle:", [(c.id, c.hp) for c in champs])
    print("El Cid hp", cid.hp, "at", cid.place.name if cid.place else None)
    print("player units:", len(pl.units))


if __name__ == "__main__":
    main()
