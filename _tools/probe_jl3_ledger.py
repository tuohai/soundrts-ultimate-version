# -*- coding: utf-8 -*-
"""jl3: fine-grained food ledger for the franks AI (franks only)."""
from __future__ import annotations

import logging
import os
import sys
import warnings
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

# Track the player resource store to see food in / out.
_prev_food = 0
log = []

from soundrts.worldunit import Creature

_orig_take = Creature.take_order


def patched_take(self, order, *a, **k):
    try:
        if getattr(self, "player", None) is TARGET and order:
            kw = str(order[0])
            if kw in ("train", "advance", "research"):
                r = list(getattr(self.player, "resources", []) or [])
                log.append(
                    (
                        world.time,
                        kw,
                        str(order[1]),
                        (r[2] // 1000) if len(r) > 2 else 0,
                    )
                )
    except Exception:
        pass
    return _orig_take(self, order, *a, **k)


Creature.take_order = patched_take

while world.time < 24 * 60 * 1000:
    world.update()
    r = list(getattr(TARGET, "resources", []) or [])
    f = (r[2] // 1000) if len(r) > 2 else 0
    if f != _prev_food and (f < _prev_food or f >= 480):
        print(
            f"t={world.time//60000}m{world.time%60000//1000:02d}s "
            f"food={f} (was {_prev_food}) w={r[1]//1000 if len(r)>1 else 0} "
            f"vils={len(getattr(TARGET,'_workers',()) or ())}"
        )
        sys.stdout.flush()
    _prev_food = f

print("\n--- food spends ---")
for t, kw, what, food_at in log:
    print(f"t={t//60000}m{t%60000//1000:02d}s {kw} {what} (food at order = {food_at})")
