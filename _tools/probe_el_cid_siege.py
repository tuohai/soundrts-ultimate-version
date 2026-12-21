# -*- coding: utf-8 -*-
"""Simulate the El Cid ch.5 siege clock: move the hero to Valencia and
check that the 10-minute countdown runs from the ARRIVAL, not from the
map start.
"""
from __future__ import annotations

import os
import sys
import warnings
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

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

# The headless probe has no pygame mixer; ``sound.pause_music`` raises
# inside the objective triggers, which aborts the trigger action BEFORE
# the trigger is removed from the list -- so the action would re-fire
# every tick.  Stub it out.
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
    world = build(5)
    pl = world.players[0]
    hero = [u for u in pl.units if u.type_name == "npc_cid_mounted"][0]
    k2 = world.grid["10,1"]
    print("t=0: hero at", hero.place.name, "defeated:", pl.has_been_defeated)

    # Run 20 ticks (6 s) BEFORE arriving, to prove the old map-start
    # timer is gone and nothing fires.
    for _ in range(20):
        world.update()
    print("t=%d: hero still %s, defeated=%s, victory=%s"
          % (world.time, hero.place.name, pl.has_been_defeated, pl.has_victory))

    # Teleport the hero onto Valencia.
    hero.move_to(k2, k2.x + 100, k2.y + 100)
    arrival_time = world.time
    print("arrived at k2 at t=%d (place=%s)" % (world.time, hero.place.name))

    # The trigger watches the square; give it a tick to notice.
    for _ in range(2):
        world.update()
    print("after arrival: siege_started=%r siege=%r objectives=%s"
          % (getattr(pl, "_script_vars", {}).get("siege_started"),
             getattr(pl, "_script_vars", {}).get("siege"),
             {k: getattr(v, "completed", None) for k, v in pl.objectives.items()}))
    wonder = [u for u in pl.units if u.type_name == "npc_wonder"]
    print("wonder spawned:", bool(wonder))

    # Now run the whole siege and watch the cut scenes.
    seen = []
    orig = pl.lang_cut_scene

    def spy(args):
        seen.append((world.time, args))
        return orig(args)

    pl.lang_cut_scene = spy

    # Track the siege counter itself.
    ticks = []
    real_add_var = pl.lang_add_var

    def spy_add(args):
        if args and str(args[0]) == "siege":
            ticks.append(world.time)
        return real_add_var(args)

    pl.lang_add_var = spy_add

    start = world.time
    for i in range(3000):
        world.update()
        if pl.has_victory:
            print("VICTORY at t=%d (%d s after arrival)"
                  % (world.time, (world.time - arrival_time) // 1000))
            break
        if pl.has_been_defeated:
            print("DEFEATED at t=%d" % world.time)
            break
    print("cut scenes:", [((t - arrival_time) // 1000, a) for t, a in seen])
    print("siege ticks (s after arrival):",
          [(t - arrival_time) // 1000 for t in ticks])
    print("objectives:", {k: getattr(v, "completed", None)
                          for k, v in pl.objectives.items()})


if __name__ == "__main__":
    main()
