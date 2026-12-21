"""crazyMod: can the robot army actually attack the revealed hidden building?

Once a detector reveals the invisible hatchery, the AI sends the army there.
Trace whether the units pick it up as a target and deal damage.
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
comps = [
    p
    for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]
robot = next(c for c in comps if c.faction == "robotique")
zerg = next(c for c in comps if c.faction == "vermine")

INVISIBLE = ("couveuse", "pouponniere", "termitiere", "laboratoire_larvaire",
             "fertiliseur_transgenetique")


def hatcheries():
    return [u for u in zerg.units
            if u.is_a_building and u.type_name in INVISIBLE]


def on_same_square(u, b):
    return (getattr(u, "place", None) is not None
            and getattr(b, "place", None) is not None
            and u.place is b.place)


def same_or_neighbor(u, b):
    up = getattr(u, "place", None)
    bp = getattr(b, "place", None)
    if up is None or bp is None:
        return False
    if up is bp:
        return True
    return bp in (up.neighbors or ())


next_report = 0
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t < next_report:
        continue
    next_report += 30000
    h = hatcheries()
    notes = robot._hidden_building_notes_alive()
    atk = robot._hidden_enemy_attack_places()
    target = notes[0] if notes else None
    same = sum(1 for u in robot.units if target and on_same_square(u, target))
    near = sum(1 for u in robot.units if target and same_or_neighbor(u, target))
    known = robot.known_enemies(target) if target else []
    print(
        f"t={t/1000:>6.0f} inv={len(h):>2} notes={len(notes):>2} "
        f"atk={len(atk):>2} sameSq={same:>3} nearSq={near:>3} "
        f"knownEnemies={len(known):>3} hp={[b.hp for b in h]}"
    )

print()
print("invisible left:", [(b.type_name, b.hp) for b in hatcheries()])
print("zerg total units:", len(zerg.units))
