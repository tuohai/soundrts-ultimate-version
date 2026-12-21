# -*- coding: utf-8 -*-
"""jl3: why do the franks not click feudal?  Track food spends."""
from __future__ import annotations

import logging
import os
import sys
import warnings
from collections import Counter
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

logging.getLogger().setLevel(logging.CRITICAL)
for _n in ("warning", "info", "debug", "error"):
    setattr(logging, _n, lambda *a, **k: None)

saved = sys.argv
sys.argv = [sys.argv[0]]
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    from soundrts import config

    config.debug_mode = 0
    config.mods = "aoe2"
    from soundrts.lib.resource import res

    res.set_mods("aoe2")
    res.load_rules_and_ai()
    from soundrts.lib.nofloat import PRECISION
    from soundrts.world import World
    from soundrts.worldclient import DirectClient, DummyClient
    from soundrts.worldplayercomputer import Computer
    from soundrts.worldunit import Worker

sys.argv = saved

MAP = ROOT / "mods" / "aoe2" / "multi" / "jl3.txt"


class _StubInterface:
    def queue_srv_event(self, *a, **k):
        pass

    def __getattr__(self, n):
        return lambda *a, **k: None


world = World([], 42)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * PRECISION)
world._build_map()
human = DirectClient("idle_human", None)
human.faction = "britons"
human.alliance = "1"
human.interface = _StubInterface()
clients = [human]
for i, fac in enumerate(["franks", "chinese", "mongols"]):
    c = DummyClient("intermediate")
    c.faction = fac
    c.alliance = str(i + 2)
    clients.append(c)
world.populate_map(clients, random_starts=False, equivalents=True)

comps = [
    p
    for p in world.players
    if isinstance(p, Computer) and getattr(p.client, "AI_type", None) == "intermediate"
]
TARGET = [c for c in comps if c.faction == "franks"][0]

# Track train orders (villager training) and their food cost.
trains = Counter()
_orig_take = Worker.take_order


def patched_take(self, order, *a, **k):
    try:
        if getattr(self, "player", None) is TARGET and order and str(order[0]) == "train":
            trains[str(order[1])] += 1
    except Exception:
        pass
    return _orig_take(self, order, *a, **k)


Worker.take_order = patched_take

last = -1
while world.time < 24 * 60 * 1000:
    world.update()
    if world.time - last < 120 * 1000:
        continue
    last = world.time
    c = TARGET
    r = list(getattr(c, "resources", []) or [])
    n_w = len(getattr(c, "_workers", ()) or ())
    try:
        hold = c._should_hold_extra_workers(n_w, "frank_villager")
    except Exception as e:
        hold = f"ERR {e}"
    try:
        phases_cur = c._plan_unmet_phase_names()
        phases_ahead = c._plan_unmet_phase_names(lookahead=True)
    except Exception:
        phases_cur = phases_ahead = []
    print(
        f"t={world.time//60000}m{world.time%60000//1000:02d}s "
        f"f={r[2]//1000} w={r[1]//1000} vils={n_w} line={c._line_nb} "
        f"hold={hold} saving_food={c._saving_food_for_age()} "
        f"saving_first={c._saving_for_first_expensive_age()} "
        f"ph_cur={phases_cur} ph_ahead={phases_ahead} "
        f"trains={dict(trains)}"
    )
    sys.stdout.flush()
