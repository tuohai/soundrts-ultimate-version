"""crazyMod z5: A/B — does building pure-defense towers cost the AI the match?

The robot plan asks for 35 + 22 + 38 = 95 ``tour_laser`` (16 gold each).
On z5 they cost only 560 gold out of millions, so the *gold* is not the
constraint — but each tower needs a builder and the plan line stays blocked
until all of them are up (300 s on one line).

This probe runs the normal seed batch twice:
  * NORMAL  — the current behaviour
  * NOTOWER — every pure-defense building is deferred forever

Usage:
  python _tools/probe_crazy_notower_ab.py 30 1 2 3 5 7 11 42 77 99 1234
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
SEEDS = [int(x) for x in sys.argv[2:]] or [1, 2, 3, 5, 7, 11, 42, 77, 99, 1234]

NOTOWER = os.environ.get("PROBE_NO_TOWERS") == "1"
if NOTOWER:
    _orig = Computer._is_pure_defense_building_type

    def _never(self, type_name):
        return _orig(self, type_name)

    Computer._is_pure_defense_building_type = _never

    def _always_defer(self, type_name):
        return _never(self, type_name)

    Computer._defense_building_deferred_for_need = _always_defer
    print("PROBE: pure-defense buildings DISABLED")

# Optional in-process patch (used by probe_crazy_ab.py to A/B the new
# fallback-production and requirement-backfill mechanisms).
_patch = os.environ.get("PROBE_AI_PATCH")
if _patch:
    exec(compile(_patch, "<PROBE_AI_PATCH>", "exec"), {"__name__": "__probe__"})
    print("PROBE: AI patch applied")

from soundrts.worldunit import Soldier

INVISIBLE = ("couveuse", "pouponniere", "termitiere", "laboratoire_larvaire",
             "fertiliseur_transgenetique")


def run_seed(seed):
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

    killed_at = None
    peak = 0
    idle_total = 0
    samples = 0
    for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
        world.update()
        arm = [u for u in robot.units if isinstance(u, Soldier) and not u.is_a_building]
        peak = max(peak, len(arm))
        workers = list(getattr(robot, "_workers", ()) or ())
        if workers:
            idle_total += len([w for w in workers if not getattr(w, "orders", None)])
            samples += 1
        inv = [u for u in zerg.units
               if u.is_a_building and u.type_name in INVISIBLE]
        if not inv:
            killed_at = world.time
            break

    inv_left = [(u.type_name, u.hp) for u in zerg.units
                if u.is_a_building and u.type_name in INVISIBLE]
    towers = len([u for u in robot.units
                  if getattr(u, "type_name", "") == "tour_laser"])
    avg_idle = (idle_total / samples) if samples else 0
    return {
        "seed": seed,
        "pass": bool(killed_at),
        "killed_s": (killed_at / 1000) if killed_at else None,
        "peak_army": peak,
        "towers": towers,
        "avg_idle": avg_idle,
        "left": inv_left,
    }


if __name__ == "__main__":
    results = []
    for seed in SEEDS:
        r = run_seed(seed)
        results.append(r)
        print(f"seed={r['seed']:>6d} {'PASS' if r['pass'] else 'FAIL'} "
              f"killed_s={r['killed_s']} peak_army={r['peak_army']} "
              f"towers={r['towers']} avg_idle={r['avg_idle']:.1f} "
              f"left={r['left']}", flush=True)
    ok = sum(1 for r in results if r["pass"])
    times = [r["killed_s"] for r in results if r["killed_s"]]
    print(f"\n=== {ok}/{len(results)} PASS ===")
    if times:
        print(f"mean kill time: {sum(times)/len(times):.0f}s  "
              f"max: {max(times):.0f}s")
