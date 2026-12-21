"""AoE2 jl3: attribute every 'stop' order to its call site and dump the
worker's order/cargo state at that moment.

The churn hypothesis: a villager walking home with food cargo has a
``go``-keyword order, so the food pass in ``_send_workers_toward_resources``
does not recognise it as "already gathering food" and issues
``stop`` + ``gather``, throwing the cargo away.
"""
from __future__ import annotations

import collections
import logging
import os
import sys
import traceback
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
    from soundrts.definitions import VIRTUAL_TIME_INTERVAL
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
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 10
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

from soundrts.worldunit.worldcreature import Creature  # noqa: E402

sites = collections.Counter()
samples = collections.defaultdict(list)
_orig_take_order = Creature.take_order


def take_order(self, order, *a, **k):
    try:
        owner = getattr(self, "player", None)
        if owner in comps and order and str(order[0]) == "stop":
            st = traceback.extract_stack()[-6:-1]
            key = " <- ".join(
                f"{f.name}:{f.lineno}" for f in reversed(st)
            )
            sites[key] += 1
            orders = getattr(self, "orders", None) or ()
            prev = []
            for o in orders[:3]:
                prev.append(
                    (
                        getattr(o, "keyword", None),
                        getattr(o, "mode", None),
                        getattr(getattr(o, "target", None), "type_name", None),
                        getattr(getattr(o, "target", None), "resource_type", None),
                    )
                )
            cargo = getattr(self, "cargo", None)
            if len(samples[key]) < 3:
                samples[key].append(
                    (
                        getattr(self, "type_name", "?"),
                        prev,
                        cargo,
                    )
                )
    except Exception:
        pass
    return _orig_take_order(self, order, *a, **k)


Creature.take_order = take_order

print(f"map={MAPNAME} seed={SEED} minutes={MINUTES}")
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()

print()
for key, n in sites.most_common(12):
    print(f"\n{n:5d}  {key}")
    for s in samples[key]:
        print(f"         unit={s[0]} orders={s[1]} cargo={s[2]}")
