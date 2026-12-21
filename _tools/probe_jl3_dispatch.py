# -*- coding: utf-8 -*-
"""jl3: why does the farm-engine wood dispatch not recover the wood?

The dispatch sends 1-2 workers to wood when the farm engine cannot buy its
next farm.  On jl3 the wood stays at 40, so either the dispatch is not
reached, or it cannot find a wood target.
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

# Instrument the dispatch.
CALLS = []
_orig = Computer._dispatch_workers_to_farm_engine_wood


def _patched(self):
    before = self._count_gatherers_for_resource(1)
    try:
        result = _orig(self)
    except Exception as exc:
        CALLS.append(("EXC", repr(exc)))
        raise
    if self._need_farm_engine_wood() or before:
        CALLS.append(
            (
                "call",
                "need=%s" % self._need_farm_engine_wood(),
                "need_wood=%s" % self._farm_engine_wood_need(),
                "on_wood_before=%s" % before,
                "sent=%s" % result,
                "known_wood=%s"
                % [
                    getattr(d, "type_name", "?")
                    for d in self._known_ok_deposits()
                    if self._deposit_resource_index(d) == 1
                ][:4],
                "perception=%s" % len(getattr(self, "perception", ()) or ()),
                "memory=%s" % len(getattr(self, "memory", ()) or ()),
            )
        )
    return result


Computer._dispatch_workers_to_farm_engine_wood = _patched


def fmt(ms):
    s = ms / 1000.0
    return f"{int(s // 60)}m{s % 60:04.1f}s"


last = -1
while world.time < 12 * 60 * 1000:
    world.update()
    if world.time - last < 60 * 1000:
        continue
    last = world.time
    c = comps[0]
    res_list = list(getattr(c, "resources", []) or [])
    food = res_list[2] if len(res_list) > 2 else 0
    wood = res_list[1] if len(res_list) > 1 else 0
    farms = [
        u for u in (getattr(c, "units", ()) or ()) if getattr(u, "auto_cultivate", 0)
    ]
    print(f"=== t={fmt(world.time)} wood={int(wood/1000)} food={int(food/1000)} "
          f"farms={len(farms)} qty={[getattr(f,'resource_qty',0) for f in farms]}")
    for rec in CALLS[-4:]:
        print(f"    {rec}")
    CALLS.clear()
    sys.stdout.flush()
