"""AoE2 jl3: food income audit — where does the food go?

Per AI per minute: food stock, how much was spent on peasants (nb_peasant
delta), what the workers gather (farm vs orchard), and the age-up state.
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
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 24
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
    p for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]
print(f"map={MAPNAME} seed={SEED} minutes={MINUTES}")

prev = {c.id: None for c in comps}
last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 60000:
        continue
    last[0] = t
    for c in comps:
        r = getattr(c, "resources", ()) or ()
        food = r[2] if len(r) > 2 else 0
        npeas = c.nb("peasant")
        p = prev[c.id]
        prev[c.id] = (food, npeas)
        if p is None:
            continue
        df = (food - p[0]) // 1000
        dn = npeas - p[1]
        states = {}
        for u in getattr(c, "_workers", ()) or ():
            orders = getattr(u, "orders", None) or ()
            kw = orders[0].keyword if orders else "idle"
            tgt = getattr(orders[0], "target", None) if orders else None
            tn = getattr(tgt, "type_name", None) or getattr(tgt, "resource_type", None) or "-"
            states[f"{kw}:{tn}"] = states.get(f"{kw}:{tn}", 0) + 1
        ups = set(getattr(c, "upgrades", None) or ())
        print(f"t={t // 1000:5d} {getattr(c, 'faction', '?'):>8} "
              f"food={food // 1000:4d} (d{df:+4d}/min) peasants={npeas} (d{dn:+d}) "
              f"feudal={'feudal_age' in ups} line={c._line_nb} "
              f"hold_extra={c._should_hold_extra_workers(len(getattr(c, '_workers', ()) or ()), 'peasant')} "
              f"states={states}")
