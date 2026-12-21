"""AoE2 jl3: why does the intermediate AI stall on ``get 6 militia``?

Prints, for one AI, the plan line, the phase gate state, the barracks
state and why ``get`` fails every turn.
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
sys.argv = [saved[0]]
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
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 12
SEED = int(sys.argv[3]) if len(sys.argv) > 3 else 42
WHICH = int(sys.argv[4]) if len(sys.argv) > 4 else 0
MAP = ROOT / "mods" / "aoe2" / "multi" / MAPNAME

world = World([], SEED)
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
for faction, alliance in [("franks", "2"), ("britons", "3"), ("franks", "4")]:
    c = DummyClient("intermediate")
    c.faction = faction
    c.alliance = alliance
    clients.append(c)
world.populate_map(clients, random_starts=False, equivalents=True)

comps = [
    p for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]
c = comps[WHICH]
print(f"AI[{WHICH}] faction={c.faction} equivalents test:")

militia = c.equivalent("militia")
print("  equivalent('militia') =", militia)
print("  makers =", rules.get_makers(militia))
mc = rules.unit_class(militia)
print("  cost =", getattr(mc, "cost", None), "requirements =", getattr(mc, "requirements", None))

orig_get = Computer.get


def traced_get(self, nb, type):
    r = orig_get(self, nb, type)
    if self is c:
        name = type if isinstance(type, str) else getattr(type, "__name__", None)
        if name in ("militia", militia):
            print(f"    get({nb},{name}) -> {r}  res={[int(x) for x in self.resources]} "
                  f"nb={self.nb(name)} future={self.future_nb(name)} "
                  f"missing={self.missing_resources(getattr(rules.unit_class(name),'cost',()) or ())}")
    return r


Computer.get = traced_get

last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 120000:
        continue
    last[0] = t
    blds = [
        (getattr(u, "type_name", "?"), len(getattr(u, "orders", None) or ()))
        for u in c.units if getattr(u, "is_a_building", False)
    ]
    print(f"t={t//1000}s line={c._line_nb} plan_line={c._plan[c._line_nb]!r} "
          f"res={[int(x) for x in c.resources]} upg={sorted(getattr(c,'upgrades',()) or ())} "
          f"nb_militia={c.nb(militia)} future={c.future_nb(militia)}")
    print(f"    blds={blds}")
    print(f"    saving={c._saving_food_for_age()} needs_food={c._age_up_needs_food()} "
          f"defer={c._defer_plan_get_token(militia, saving_for_feudal=c._saving_food_for_age())}")
