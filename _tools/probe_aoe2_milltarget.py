"""AoE2 jl3: why is the mill build order never issued?"""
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
    from soundrts.worldplayercomputer_sc_build import choose_build_target
sys.argv = saved

logging.disable(logging.WARNING)
config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()

MAPNAME = sys.argv[1] if len(sys.argv) > 1 else "jl3.txt"
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 3
SEED = int(sys.argv[3]) if len(sys.argv) > 3 else 42
MAP = ROOT / "mods" / "aoe2" / "multi" / MAPNAME

world = World([], SEED)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * 1000)
world._build_map()


class _StubInterface:
    def queue_srv_event(self, *args, **kwargs):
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
    p
    for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]

mill_cls = rules.unit_class("mill")
farm_cls = rules.unit_class("farm")

last = [0]
done = set()
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 60000:
        continue
    last[0] = t
    print(f"===== t={t // 1000}s =====")
    for c in comps:
        if id(c) in done:
            continue
        done.add(id(c))
        res = [round(x / 1000) for x in getattr(c, "resources", ())]
        print(f"  {getattr(c, 'faction', '?')}: res={res} nb_tc={c.nb('town_center')}")
        # replicate build_or_train_or_upgradeto_or_summon for the mill
        makers = rules.get_makers("mill")
        print(f"      mill makers[:3]={makers[:3]} nb_maker={c.nb(makers[0])}")
        print(f"      _get_requirements(mill)={c._get_requirements(mill_cls)}")
        print(f"      gather(mill.cost)={c.gather(mill_cls.cost, mill_cls.population_cost)}")
        stores = tuple(getattr(mill_cls, "storable_resource_types", ()) or ())
        print(f"      stores={stores} "
              f"blocked_by_wood_reserve={c._warehouse_spend_blocked_by_wood_reserve(mill_cls.cost, stores=stores)}")
        starting = c._builders_place()
        print(f"      builders_place={starting}")
        tgt = choose_build_target(c, mill_cls, starting_place=starting,
                                  resource_type=stores[0] if stores else None)
        print(f"      choose_build_target(resource3)={tgt}")
        tgt2 = choose_build_target(c, mill_cls, starting_place=starting, resource_type=None)
        print(f"      choose_build_target(None)={tgt2}")
        # farm
        print(f"      farm reqs satisfied={c.has('mill')} "
              f"choose_build_target(farm)={choose_build_target(c, farm_cls, starting_place=starting, resource_type='resource3')}")
