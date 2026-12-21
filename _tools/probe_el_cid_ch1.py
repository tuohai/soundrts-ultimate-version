# -*- coding: utf-8 -*-
"""Probe the El Cid ch.1 map: which units exist, can they move, and what
does the tournament objective look like?

Answers two questions the user asked:
  1. How is the "trial by combat" (比武场试炼) in ch.1 supposed to be won?
  2. Why can't El Cid move at all -- is ``speed`` missing from his rules?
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
    print("=== ch.1 units ===")
    for u in pl.units:
        print("  player unit: %-24s hp=%s place=%s speed=%s"
              % (u.type_name, u.hp, u.place.name, getattr(u, "speed", "?")))

    for p in world.players[1:]:
        for u in p.units:
            print("  %-8s unit: %-24s hp=%s place=%s speed=%s"
                  % (p.name, u.type_name, u.hp, u.place.name,
                     getattr(u, "speed", "?")))

    print()
    print("=== rules table ===")
    for name in ("npc_cid", "npc_cid_mounted", "knight", "soldier"):
        uc = rules.unit_class(name)
        if uc is None:
            print("  %-18s -> None" % name)
            continue
        print("  %-18s speed=%r hp_max=%r mdg=%r"
              % (name,
                 rules.class_rules_attr(uc, "speed", None),
                 rules.class_rules_attr(uc, "hp_max", None),
                 rules.class_rules_attr(uc, "mdg", None)))

    print()
    print("=== objectives ===")
    for k, v in pl.objectives.items():
        print("  %-20s completed=%r text=%r"
              % (k, getattr(v, "completed", None),
                 getattr(v, "text", None) or getattr(v, "description", None)))

    print()
    print("=== triggers firing? ===")
    print("  script vars:", getattr(pl, "_script_vars", {}))


if __name__ == "__main__":
    main()
