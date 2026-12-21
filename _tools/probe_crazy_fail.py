"""crazyMod z5: repeat a seed until it FAILS, then dump the AI's state.

The seed-5 regression is *nondeterministic* (same seed -> 2 PASS / 1 FAIL),
so a single run proves nothing.  This probe reruns the same seed until the
hidden base survives, and then dumps everything that matters:

  * the AI's hidden-building notes (keyed by handle)
  * the permanent "suspect squares" table
  * which strike planes were allowed to advance
  * where the detectors are and what they were told to do
  * every invisible enemy building that is still standing
"""
from __future__ import annotations

import os
import sys
import warnings
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

saved = sys.argv
sys.argv = [saved[0] if saved else "probe"]
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    from soundrts import config
    from soundrts.definitions import VIRTUAL_TIME_INTERVAL
    from soundrts.lib.nofloat import PRECISION as P
    from soundrts.lib.resource import res
    from soundrts.world import World
    from soundrts.worldclient import DummyClient
    from soundrts.worldplayercomputer import Computer
    sys.argv = saved

config.mods = "crazyMod9beta10"
res.set_mods("crazyMod9beta10")
res.load_rules_and_ai()

MAP = ROOT / "mods" / "crazyMod9beta10" / "multi" / "z5.txt"
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 30
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 5
TRIES = int(sys.argv[3]) if len(sys.argv) > 3 else 6

INVISIBLE = ("couveuse", "pouponniere", "termitiere", "laboratoire_larvaire",
             "fertiliseur_transgenetique", "incubateur_demultiplicateur")


def run_once(seed, minutes, trace=False):
    world = World([], seed)
    world._parse_map(MAP.read_text(encoding="utf-8"))
    world.square_width = int(world.square_width * P)
    world._build_map()
    clients = []
    for i, fac in enumerate(["vermine", "robotique"], start=1):
        c = DummyClient("intermediate")
        c.faction = fac
        c.alliance = str(i)
        clients.append(c)
    world.populate_map(clients, random_starts=False, equivalents=True)
    comps = [
        p for p in world.players
        if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
    ]
    robot = next(c for c in comps if c.faction == "robotique")
    zerg = next(c for c in comps if c.faction == "vermine")

    timeline = []
    for _ in range(int(minutes * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
        world.update()
        inv = [u for u in zerg.units
               if u.is_a_building and u.type_name in INVISIBLE]
        if not inv:
            return True, world.time / 1000, None
        if trace:
            notes = robot._hidden_building_notes_alive()
            timeline.append((
                world.time / 1000,
                [(n.type_name, getattr(n.place, "name", None),
                  getattr(n, "hp", None)) for n in notes],
                [(u.type_name, u.hp, u.place.name if u.place else None)
                 for u in inv],
            ))
    return False, None, (robot, zerg, timeline)


def dump(robot, zerg, timeline):
    print("\n===== FAILURE DUMP =====")
    notes = getattr(robot, "_hidden_building_notes", None) or {}
    print("notes:")
    for key, entry in notes.items():
        place, seen_at, type_name, bid = entry
        print(f"   key={key} place={getattr(place, 'name', None)} "
              f"seen_at={seen_at} type={type_name} id={bid}")
    print("alive notes:", [
        (n.type_name, getattr(n.place, "name", None), getattr(n, "hp", None))
        for n in robot._hidden_building_notes_alive()])
    print("suspects:", [
        getattr(s, "name", None) for s in robot._hidden_base_suspect_places()])
    print("perceived enemy buildings:",
          len(robot._perceived_enemy_buildings()))
    print("ever_saw_enemy:", getattr(robot, "_ever_saw_enemy", None))
    print("hostile alive:", robot._hostile_players_still_alive())
    print("needs sweep:", robot._hidden_enemy_needs_sweep())
    print("sweep active:", getattr(robot, "_hidden_enemy_sweep_active", None))
    targets = robot._hidden_enemy_sweep_targets()
    print("sweep targets:", [getattr(t, "name", None) for t in targets])
    su = robot._hidden_enemy_strike_units()
    print("strike units:", [u.type_name for u in su])
    print("ready planes:", sorted(
        robot._hidden_enemy_strike_planes_ready(
            su, robot._hidden_enemy_attack_targets())))
    print("committed:",
          [u.type_name for u in robot._hidden_enemy_committed_strike_units()])
    for u in robot._sweep_detector_units():
        assign = getattr(robot, "_sweep_assignments", {}) or {}
        tgt = assign.get(id(u))
        print(f"   det {u.type_name}@{getattr(getattr(u,'place',None),'name',None)}"
              f" -> {getattr(tgt,'name',None)} orders={[o.keyword for o in (u.orders or [])]}"
              f" hp={u.hp}")
    print("inv enemy buildings:")
    for u in zerg.units:
        if u.is_a_building and u.type_name in INVISIBLE:
            print(f"   {u.type_name} hp={u.hp} place="
                  f"{getattr(u.place,'name',None)} id={u.id}")
    print("zerg army:", len([u for u in zerg.units
                             if getattr(u, "is_a_building", False) is False]))
    print("robot army:", len([u for u in robot.units
                              if getattr(u, "is_a_building", False) is False]))
    print("timeline (last 40 samples):")
    for t, nts, invs in timeline[-40:]:
        print(f"   t={t:>7.0f} notes={nts} inv={invs}")


if __name__ == "__main__":
    for i in range(TRIES):
        ok, killed, extra = run_once(SEED, MINUTES, trace=True)
        print(f"try {i}: {'PASS' if ok else 'FAIL'} killed_s={killed}",
              flush=True)
        if not ok:
            dump(*extra)
            break
