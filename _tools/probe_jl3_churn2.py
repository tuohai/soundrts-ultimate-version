# -*- coding: utf-8 -*-
"""jl3: count gather-order re-issues and the continuous-gather progress they waste."""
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
TARGET = comps[0]

# Instrument Worker.take_order to see gather re-issues.
stats = Counter()
wasted = 0.0
_orig_take_order = Worker.take_order


def patched_take_order(self, order, *a, **k):
    try:
        old_orders = list(getattr(self, "orders", None) or ())
        old_gather = None
        for o in old_orders:
            if getattr(o, "keyword", None) == "gather":
                old_gather = o
                break
        new_is_gather = bool(order) and str(order[0]) == "gather"
        if old_gather is not None and new_is_gather:
            old_tgt = getattr(old_gather, "target", None)
            new_id = order[1] if len(order) > 1 else None
            same = old_tgt is not None and getattr(old_tgt, "id", None) == new_id
            accum = float(getattr(old_gather, "_cont_accum", 0.0) or 0.0)
            stats["reissue_same_target" if same else "reissue_other_target"] += 1
            global wasted
            wasted += accum
    except Exception:
        pass
    return _orig_take_order(self, order, *a, **k)


Worker.take_order = patched_take_order

last = -1
while world.time < 13 * 60 * 1000:
    world.update()
    if world.time - last < 60 * 1000:
        continue
    last = world.time
    r = list(getattr(TARGET, "resources", []) or [])
    print(
        f"t={world.time // 60000}m{world.time % 60000 // 1000:02d}s "
        f"food={r[2] // 1000} wood={r[1] // 1000} "
        f"reissues={dict(stats)} wasted_accum={wasted:.1f}"
    )
    sys.stdout.flush()
