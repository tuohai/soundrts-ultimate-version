"""AoE2 jl3: measure the intermediate AI's military waves over time.

Prints, per minute: villagers, farms, army size, gold/wood/food, and whether a
real (non-scout) attack wave was launched at the human.
"""
from __future__ import annotations

import collections
import logging
import os
import sys
import warnings
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

saved = sys.argv
sys.argv = [saved[0] if saved else "probe"]
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    from soundrts import config
    from soundrts.definitions import VIRTUAL_TIME_INTERVAL, rules
    from soundrts.lib.resource import res
    from soundrts.world import World
    from soundrts.worldclient import DirectClient, DummyClient
    from soundrts.worldplayercomputer import Computer
    from soundrts.worldunit.worldcreature import Creature

    sys.argv = saved

logging.disable(logging.WARNING)
config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()

MAP = ROOT / "mods" / "aoe2" / "multi" / "jl3.txt"
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 20
N_AI = int(sys.argv[2]) if len(sys.argv) > 2 else 3

world = World([], 42)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * 1000)
world._build_map()


class _StubInterface:
    def queue_srv_event(self, *a, **k):
        pass

    def __getattr__(self, name):
        return lambda *a, **k: None


human = DirectClient("idle_human", None)
human.faction = "britons"
human.alliance = "1"
human.interface = _StubInterface()
clients = [human]
factions = ["franks", "britons", "franks"]
for i in range(N_AI):
    c = DummyClient("intermediate")
    c.faction = factions[i % len(factions)]
    c.alliance = str(i + 2)
    clients.append(c)
world.populate_map(clients, random_starts=False, equivalents=True)

comps = [
    p
    for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]

# Track army sizes that actually leave the base to attack the human.
orig_take = Creature.take_order
attacks = collections.defaultdict(list)  # comp index -> [(t, n_units)]


def take(self, order, *a, **k):
    if order and str(order[0]) == "attack" and getattr(self, "player", None) in comps:
        idx = comps.index(self.player)
        n = sum(
            1
            for u in comps[idx].units
            if getattr(u, "speed", 0) > 0 and getattr(u, "type_name", "") != "scout_cavalry"
        )
        attacks[idx].append((self.world.time // 1000, n))
    return orig_take(self, order, *a, **k)


Creature.take_order = take

last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 60000:
        continue
    last[0] = t
    for i, c in enumerate(comps):
        units = collections.Counter(
            getattr(u, "type_name", "?") for u in c.units
        )
        army = {
            k: v
            for k, v in units.items()
            if k
            not in (
                "frank_villager", "briton_villager", "chinese_villager",
                "town_center", "house", "farm", "mill", "frank_mill",
                "briton_mill", "barracks", "frank_barracks", "sheep",
                "scout_cavalry", "buildingsite",
            )
        }
        print(
            f"t={t//1000:4d}s AI{i} res={[round(x/1000) for x in c.resources[:3]]} "
            f"vils={len(c._workers)} farms={units.get('farm',0)} army={army} "
            f"ages={[u for u in (getattr(c,'upgrades',None) or []) if 'age' in u]}"
        )

print()
for i, c in enumerate(comps):
    atk = attacks[i]
    big = [(t, n) for t, n in atk if n >= 3]
    print(f"AI{i}: total attack orders={len(atk)} big(>=3)={big[:12]}")
    # first attack with a meaningful army
    first = next((t for t, n in atk if n >= 3), None)
    print(f"      first wave with >=3 units at t={first}s" if first else "      NO WAVE")
