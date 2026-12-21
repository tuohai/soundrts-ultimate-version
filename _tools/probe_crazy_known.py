"""crazyMod: why does known_enemies() not see the revealed invisible building?"""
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


next_report = 0
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t < next_report:
        continue
    next_report += 60000
    notes = robot._hidden_building_notes_alive()
    if not notes:
        continue
    b = notes[0]
    place = b.place
    ke = robot.known_enemies(place)
    perc = b in robot.perception
    print(
        f"t={t/1000:>6.0f} bldg={b.type_name} "
        f"perc={perc} known={len(ke)} "
        f"vuln={getattr(b, 'is_vulnerable', None)} "
        f"invis={getattr(b, 'is_invisible', None)} "
        f"isEnemy={robot.is_an_enemy(b)} "
        f"det={b in robot.detected_units} "
        f"placeObs={place in robot.observed_squares} "
        f"objs={len(place.objects)} "
        f"players={len(world.players)} "
        f"hostile={len([p for p in world.players if robot.player_is_a_hostile_enemy(p)])}"
    )
    if perc:
        # Is the zerg player hostile?
        print("   zerg hostile?", robot.player_is_a_hostile_enemy(zerg))
        print("   zerg player in world.players?", zerg in world.players)
        print("   known_enemies:", [(o.type_name, o.id) for o in ke])
        print("   place objects:", [(o.type_name, getattr(o, "is_vulnerable", None))
                                    for o in place.objects])
        break
