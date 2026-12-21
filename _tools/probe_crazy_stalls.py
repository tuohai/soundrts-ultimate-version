"""crazyMod z5: is the ROBOT's stall caused by the *plan* or by *no income*?

Two candidate explanations for the 300 s stall on ``get 28 canon_plasma``:
  (a) the AI is broke / has no workers left to build with,
  (b) the AI has money and workers but the plan token is *unreachable*
      (its requirement ``accelerateur_de_particules`` is missing and the
      AI never builds it).

This probe reports, for the whole run:
  * gold, wood, worker count, idle-worker count
  * the current plan line and how long it has been held
  * whether the plan line changed at all

and flags every "stall" (a line held for > 60 s) together with the
economy state at that moment.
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
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 25
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 42

world = World([], SEED)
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
robot = next(
    p for p in world.players
    if getattr(p, "AI_type", None) == "intermediate"
    and p.faction == "robotique"
)


def eco():
    resv = robot.resources or ()
    workers = list(getattr(robot, "_workers", ()) or ())
    idle = len([w for w in workers if not getattr(w, "orders", None)])
    return resv[0], resv[1], len(workers), idle


last_line = None
held_since = 0.0
stalls = []
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    line = robot._line_nb
    t = world.time / 1000
    if line != last_line:
        held = t - held_since
        if held >= 60:
            g, w, nw, idle = eco()
            stalls.append((last_line, robot._plan[last_line], held, g, w, nw, idle))
        last_line = line
        held_since = t
    if t >= MINUTES * 60:
        break

g, w, nw, idle = eco()
held = world.time / 1000 - held_since
if held >= 60:
    stalls.append((last_line, robot._plan[last_line], held, g, w, nw, idle))

print(f"=== stalls (plan line held >= 60 s), seed {SEED} ===")
total = 0.0
for line, text, held, g, w, nw, idle in stalls:
    total += held
    print(f"  line {line:>3} held {held:>5.0f}s  gold={g:<9} wood={w:<9} "
          f"workers={nw:<3} idle={idle:<3}  {text!r}")
print(f"\ntotal stalled time: {total:.0f}s out of {MINUTES*60}s")
print("legend: gold/wood are banked amounts; a stall with a big gold bank")
print("        means the PLAN is unreachable, not that the AI is broke.")
