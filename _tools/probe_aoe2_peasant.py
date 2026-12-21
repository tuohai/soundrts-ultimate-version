"""AoE2 jl3: why does the intermediate AI not train peasants / click feudal?

Monkey-patches ``Computer.gather`` and ``Computer.build_or_train_or_upgradeto_or_summon``
to log every attempt for the current get line, plus the AI's food/wood stock.
"""
from __future__ import annotations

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
sys.argv = saved

logging.disable(logging.WARNING)
config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()

MAPNAME = sys.argv[1] if len(sys.argv) > 1 else "jl3.txt"
MINUTES = float(sys.argv[2]) if len(sys.argv) > 2 else 6
SEED = int(sys.argv[3]) if len(sys.argv) > 3 else 42
MAP = ROOT / "mods" / "aoe2" / "multi" / MAPNAME


class _StubInterface:
    def queue_srv_event(self, *args, **kwargs):
        pass

    def __getattr__(self, name):
        return lambda *a, **k: None


world = World([], SEED)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * 1000)
world._build_map()

human = DirectClient("idle_human", None)
human.faction = "britons"
human.alliance = "1"
human.interface = _StubInterface()
clients = [human]
for faction, alliance in [("franks", "2"), ("britons", "3"), ("franks", "4")]:
    c = DummyClient("intermediate")
    c.faction = faction
    c.alliance = alliance
    clients.append(c)
world.populate_map(clients, random_starts=False, equivalents=True)

comps = [
    p
    for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]
WATCH = comps[1]  # britons

_orig_gather = Computer.gather
_orig_bt = Computer.build_or_train_or_upgradeto_or_summon
log = []


def gather(self, cost, population):
    if self is not WATCH:
        return _orig_gather(self, cost, population)
    r = self.resources
    missing = self.missing_resources(cost)
    head = self._population_headroom()
    av = self.available_population
    used = self.used_population
    lim = self.world.population_limit
    rv = _orig_gather(self, cost, population)
    if not missing:
        log.append(
            (
                self.world.time // 1000,
                "gather",
                tuple(round(x / 1000) for x in cost),
                tuple(round(x / 1000) for x in r[:3]),
                tuple(missing),
                rv,
                f"head={head} avail={av} used={used} limit={lim} "
                f"reserve={round(self._plan_expensive_wood_reserve(ignore_age_defer=True) / 1000)} "
                f"farmw={round(self._age_up_farm_wood_reserve() / 1000)} "
                f"woodneed={round(self._food_building_wood_need() / 1000)} "
                f"chain={round(self._food_provider_chain_wood() / 1000)} "
                f"planwood={round(self._plan_wood_building_cost(ignore_age_defer=True) / 1000)}",
            )
        )
    return rv


def bt(self, t, nb=1):
    if self is not WATCH:
        return _orig_bt(self, t, nb)
    name = t if isinstance(t, str) else getattr(t, "__name__", "?")
    before = len(getattr(self, "_workers", ()) or ())
    rv = _orig_bt(self, t, nb)
    if name in ("peasant", "frank_villager", "town_center", "house", "mill", "farm"):
        log.append(
            (
                self.world.time // 1000,
                "bt",
                name,
                nb,
                tuple(round(x / 1000) for x in self.resources[:3]),
                before,
                len(getattr(self, "_workers", ()) or ()),
                rv,
            )
        )
    return rv


Computer.gather = gather
Computer.build_or_train_or_upgradeto_or_summon = bt

# --- villager death tracking -------------------------------------------
from soundrts.worldunit.worldcreature import Creature  # noqa: E402

_orig_die = Creature.die


def die(self, attacker=None, *a, **k):
    try:
        tn = getattr(self, "type_name", "?")
        owner = getattr(self, "player", None)
        if owner in comps and not getattr(self, "is_a_building", False):
            log.append(
                (
                    self.place.world.time // 1000 if self.place else -1,
                    "died",
                    tn,
                    getattr(owner, "faction", "?"),
                    getattr(attacker, "type_name", None),
                    getattr(getattr(attacker, "player", None), "faction", None),
                )
            )
    except Exception:
        pass
    return _orig_die(self, attacker, *a, **k)


Creature.die = die

print(f"map={MAPNAME} seed={SEED} minutes={MINUTES} watch={WATCH.faction}")

for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()

for row in log:
    print(row)
