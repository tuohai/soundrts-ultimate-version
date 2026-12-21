# -*- coding: utf-8 -*-
"""Probe: verify every El Cid chapter with its CAMPAIGN layer active.

The campaign's own ``rules.txt`` / ``ui/style.txt`` only reach the engine
when ``res.set_campaign(campaign)`` is called -- a probe that forgets that
sees every ``npc_*`` unit as an unknown type and reports empty armies.

``square_width`` must also be scaled by ``PRECISION`` (see
``World.load_and_build_map``); without that the map has no usable space
and no unit can be placed.

This probe therefore loads the campaign the way the game does and then
reports, per chapter:
  * the player's starting units,
  * every ``npc_*`` type that the chapter spawns, whether the rules know
    it, and whether it has a style ``title`` (a missing title means
    ``EntityView.short_title`` is empty and the entity is neither
    Tab-selectable nor click-targetable).
"""
from __future__ import annotations

import logging
import os
import sys
import warnings
from collections import Counter
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

saved = sys.argv
sys.argv = [saved[0] if saved else "probe"]
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    import pygame

    pygame.init()
    pygame.display.set_mode((64, 64))
    from soundrts import config
    from soundrts.definitions import rules, style
    from soundrts.lib.nofloat import PRECISION
    from soundrts.lib.resource import res
    from soundrts.world import World
    from soundrts.worldclient import DirectClient

sys.argv = saved

config.mods = "aoe2"
res.set_mods("aoe2")
campaign = res.find_campaign("El Cid")
if campaign is None:
    raise SystemExit("El Cid campaign not found")
res.set_campaign(campaign)
res.load_rules_and_ai()
res.load_style()
logging.disable(logging.WARNING)

BASE = Path("mods/aoe2/single/El Cid")

for chapter in sorted(BASE.glob("[0-9].txt")):
    if chapter.name == "0.txt":
        continue
    world = World([], 42)
    world._parse_map(chapter.read_text(encoding="utf-8"))
    world.square_width = int(world.square_width * PRECISION)
    world._build_map()
    client = DirectClient("player1", None)
    client.faction = getattr(world, "player_faction", None) or "spanish"
    client.alliance = None
    world.populate_map([client], random_starts=False)
    world._update_buckets()
    print("=" * 74)
    print("CHAPTER", chapter.name, "faction", client.faction)
    for p in world.players:
        names = Counter(u.type_name for u in p.units)
        print("  %-9s num=%-4s %s" % (
            type(p).__name__, getattr(p, "number", None),
            names.most_common(10)))
    npc_types = set()
    for p in world.players:
        for u in p.units:
            if u.type_name.startswith("npc_"):
                npc_types.add(u.type_name)
    for t in sorted(npc_types):
        title = style.get(t, "title", warn_if_not_found=False)
        print("    %-24s rules=%-5s title=%s" % (
            t, rules.unit_class(t) is not None, title))
    print()
