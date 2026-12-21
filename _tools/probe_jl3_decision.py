# -*- coding: utf-8 -*-
"""jl3: instrument the attack decision (why no raid happens)."""
from pathlib import Path
import os
import sys

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from soundrts import config

config.mods = "aoe2"

from soundrts.lib.resource import res

res.set_mods("aoe2")
res.load_rules_and_ai()

from soundrts.definitions import VIRTUAL_TIME_INTERVAL
from soundrts.lib.nofloat import PRECISION
from soundrts.world import World
from soundrts.worldclient import DummyClient
from soundrts.worldplayercomputer import Computer
from soundrts.worldunit import Soldier

MAP = ROOT / "mods" / "aoe2" / "multi" / "jl3.txt"

world = World([], 42)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * PRECISION)
world._build_map()

clients = []
for i, (fac, ai) in enumerate(
    [("britons", "intermediate"), ("franks", "intermediate"), ("mongols", "intermediate")],
    start=1,
):
    c = DummyClient(ai)
    c.faction = fac
    c.alliance = str(i)
    clients.append(c)
world.populate_map(clients, random_starts=False, equivalents=True)

comps = [
    p
    for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]

LOG = []

_ORIG_EVENTUALLY_ATTACK = Computer._eventually_attack


def _eventually_attack(self, places):
    units = list(self._idle_fighters)
    if not units:
        return
    from soundrts.ai_brain import assign_attack_groups_with_home

    def _menace_of(u):
        if getattr(u, "speed", 0) > 0:
            return int(getattr(u, "menace", 0) or 0)
        return 0

    homes = self._home_base_places()
    home_ids = {id(p) for p in homes}
    groups = assign_attack_groups_with_home(
        places,
        units,
        _menace_of,
        self.enemy_menace,
        self._attack_ratio,
        homes,
        prefer_ids=getattr(self, "_home_guard_ids", ()),
    )
    detail = []
    for place, group in groups:
        em = self.enemy_menace(place)
        gm = sum(_menace_of(u) for u in group)
        should = self._units_should_attack(group, place)
        detail.append(
            f"place_em={em:.0f} group={gm} n={len(group)} "
            f"need={em * self._attack_ratio // 100:.0f} should={should}"
        )
    LOG.append(
        f"t={world.time/1000:5.0f}s {self.faction:9s} ratio={self._attack_ratio} "
        f"units={[(u.type_name, _menace_of(u)) for u in units]} "
        f"places={len(places)} | " + " ; ".join(detail)
    )
    return _ORIG_EVENTUALLY_ATTACK(self, places)


Computer._eventually_attack = _eventually_attack

LIMIT = int(sys.argv[1]) * 60 * 1000 if len(sys.argv) > 1 else 20 * 60 * 1000
ticks = int(LIMIT / VIRTUAL_TIME_INTERVAL)
for i in range(ticks):
    world.update()
    if len(LOG) > 400:
        break

for line in LOG[-40:]:
    print(line)
