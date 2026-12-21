"""AoE2 jl3: find who re-issues a gather order for an already-gathering worker.

Patches ``Creature.take_order`` and reports the caller frames whenever a
worker that already has a ``gather`` order receives a *new* ``gather``
order.  A fresh GatherOrder resets the continuous-gather progress
(``_cont_accum`` / ``_cont_last_t``), so every re-issue throws away the
work the farmer had already done.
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
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 8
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

from soundrts.worldunit.worldcreature import Creature  # noqa: E402

_orig = Creature.take_order
sites = collections.Counter()
same_target = collections.Counter()
total = collections.Counter()


def take_order(self, order, *a, **k):
    try:
        owner = getattr(self, "player", None)
        if owner in comps and order and str(order[0]) == "gather":
            orders = getattr(self, "orders", None) or ()
            had = None
            for o in orders:
                if getattr(o, "keyword", None) == "gather":
                    had = o
                    break
            if had is not None:
                old_id = getattr(had, "target", None)
                new_id = getattr(self, "_new_gather_target", None)
                total["reissue"] += 1
                same_target[
                    "same" if (old_id is not None and old_id == new_id) else "diff"
                ] += 1
                stack = traceback.extract_stack()
                sig = []
                for fr in stack[-6:-1]:
                    sig.append(f"{Path(fr.filename).name}:{fr.lineno}:{fr.name}")
                sites[" <- ".join(reversed(sig))] += 1
    except Exception:
        pass
    return _orig(self, order, *a, **k)


Creature.take_order = take_order

for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()

print(f"map={MAPNAME} seed={SEED} minutes={MINUTES}")
print(f"re-issues: {dict(total)}  same/diff target: {dict(same_target)}")
print("\ntop call sites:")
for site, n in sites.most_common(12):
    print(f"  {n:5d}  {site}")
