"""AoE2 jl3: measure the real food income rate and worker gather modes."""
from __future__ import annotations

import logging
import os
import sys
import warnings
from collections import Counter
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
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 20
SEED = int(sys.argv[3]) if len(sys.argv) > 3 else 42
WHICH = int(sys.argv[4]) if len(sys.argv) > 4 else 1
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
players = list(world.players)
comps = [
    p for p in players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]
target = comps[WHICH]
print(f"watching {getattr(target, 'faction', '?')} line={target._line_nb}")

last = [0]
prev_food = [None]
prev_t = [None]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 60000:
        continue
    last[0] = t
    food = target.resources[2]
    rate = ""
    if prev_food[0] is not None:
        rate = f" food_rate={(food - prev_food[0]) / ((t - prev_t[0]) / 1000.0):+.2f}/s"
    prev_food[0] = food
    prev_t[0] = t
    farms = [u for u in target.units if getattr(u, "type_name", "") == "farm"]
    farm_info = [(getattr(u, "resource_qty", 0), getattr(u, "current_production_mode", None)) for u in farms]
    # gather order details
    modes = Counter()
    places = []
    for w in target._workers:
        o = w.orders[0] if w.orders else None
        if o is None:
            modes["idle"] += 1
            continue
        kw = o.keyword
        tgt = getattr(o, "target", None)
        modes[(kw, getattr(tgt, "type_name", None))] += 1
        if kw == "gather":
            pl = getattr(tgt, "place", None)
            places.append((getattr(tgt, "type_name", None), (pl.x, pl.y) if pl else None))
    blds = [(getattr(u, "type_name", "?"),
             (u.place.x, u.place.y) if getattr(u, "place", None) else None)
            for u in target.units if getattr(u, "is_a_building", False)]
    print(f"t={t//1000:>4}s food={food//1000}{rate} farms={farm_info}")
    print(f"      modes={dict(modes)}")
    print(f"      blds={blds}")
    print(f"      gather_places={places}")
