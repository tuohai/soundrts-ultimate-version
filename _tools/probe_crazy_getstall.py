"""crazyMod z5: why does the ROBOT AI stall on a get line for minutes?

On z5 the robot sits on ``get supercalculateur`` for 300+ s with ~2 M gold
in the bank.  Money is not the constraint -- the *plan* is.  This probe
instruments the get-line machinery and prints, once per second:
  * the current plan line,
  * for each token on that line: owned count, pending count, missing,
  * whether the maker exists and whether the maker is trainable.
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
    from soundrts.definitions import VIRTUAL_TIME_INTERVAL, rules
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

# --- instrument _get so we see every attempt and its outcome ------------
GETLOG = []
_orig_get = Computer._get


def _get(self, nb, types):
    before = len(self.units)
    r = _orig_get(self, nb, types)
    if isinstance(types, str):
        types = [types]
    names = [getattr(t, "__name__", str(t)) for t in types]
    if not r:
        GETLOG.append(
            (self.world.time / 1000, self._line_nb, names, nb,
             [getattr(u, "type_name", "?") for u in self.units[before:]])
        )
    return r


Computer._get = _get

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

last_line = None
line_since = 0.0
next_report = 0
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    line = robot._line_nb
    if line != last_line:
        t = world.time / 1000
        if last_line is not None:
            print(f"  line {last_line} -> {line} at t={t:.0f}s "
                  f"(held {t - line_since:.0f}s)  "
                  f"plan={robot._plan[last_line]!r}")
        last_line = line
        line_since = t
    if world.time < next_report:
        continue
    next_report += 60000
    t = world.time / 1000
    resv = robot.resources or ()
    print(f"[t={t:.0f}s] line={line} {robot._plan[line]!r} "
          f"gold={resv[0]} wood={resv[1]} "
          f"buildsites={len([u for u in robot.units if getattr(u, 'is_a_building', False) and type(u).__name__ == 'BuildingSite'])}")

print("\n=== failed _get calls (last 40) ===")
for row in GETLOG[-40:]:
    print(f"  t={row[0]:.0f}s line={row[1]} get({row[3]}, {row[2]}) "
          f"-> made {row[4]}")
