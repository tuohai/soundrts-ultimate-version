# -*- coding: utf-8 -*-
"""jl3: EXPERIMENT - patch _send_workers_toward_resources to avoid wood<->food ping-pong.

Hypothesis: the dark-age food request (500 food) and the dark-age wood request
(175 barracks) alternate every AI turn, so each pass yanks the worker that the
previous pass just assigned.  If we make the *food* pass leave a worker that is
already on wood alone when wood is short, and vice-versa, the worker stays put.
"""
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


# ---- EXPERIMENT PATCH -------------------------------------------------
_orig_send = Computer._send_workers_toward_resources


def patched_send(self, resource_indices, max_workers=None):
    if not resource_indices:
        return 0
    indices = list(resource_indices)
    # Do not fight the previous pass: if this pass wants food and the worker is
    # already on wood while wood is short, leave it alone.
    if 2 in indices and 1 not in indices:
        n_w = max(1, len(getattr(self, "_workers", ()) or ()))
        wood_cap = self._wood_gather_worker_cap(n_w)
        wood_now = 0
        for u in getattr(self, "_workers", ()) or ():
            orders = getattr(u, "orders", None) or ()
            o = orders[0] if orders else None
            if getattr(o, "keyword", None) == "gather" and self._target_resource_index(
                getattr(o, "target", None)
            ) == 1:
                wood_now += 1
        if wood_now >= wood_cap:
            # Wood cap already full: strip the food index from this pass.
            indices = [i for i in indices if i != 2]
            if not indices:
                return 0
    return _orig_send(self, indices, max_workers=max_workers)


Computer._send_workers_toward_resources = patched_send
# -----------------------------------------------------------------------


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

last = -1
while world.time < 16 * 60 * 1000:
    world.update()
    if world.time - last < 60 * 1000:
        continue
    last = world.time
    print(f"=== t={world.time // 60000}m{world.time % 60000 // 1000:02d}s")
    for c in comps:
        r = list(getattr(c, "resources", []) or [])
        farms = sum(
            1
            for u in getattr(c, "units", ()) or ()
            if getattr(u, "type_name", None) == "farm"
        )
        soldiers = sum(
            1
            for u in getattr(c, "units", ()) or ()
            if not getattr(u, "is_a_building", False)
            and getattr(u, "type_name", None) not in (None, "frank_villager", "chinese_villager", "mongol_herdsman", "peasant")
        )
        print(
            f"  {c.faction}: g={r[0] // 1000} w={r[1] // 1000} f={r[2] // 1000} "
            f"farms={farms} soldiers={soldiers} up={sorted(getattr(c, 'upgrades', []) or [])}"
        )
    sys.stdout.flush()
