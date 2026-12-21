# -*- coding: utf-8 -*-
"""AoE2 jl3: why is the wood income ~0 even with 3 lumberjacks?

Tracks every worker that has a gather order on wood: the target, the
target's remaining qty, and whether the worker is walking or harvesting.
"""
from __future__ import annotations

import collections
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
MINUTES = float(sys.argv[2]) if len(sys.argv) > 2 else 6
SEED = int(sys.argv[3]) if len(sys.argv) > 3 else 42
MAP = ROOT / "mods" / "aoe2" / "multi" / MAPNAME


class _StubInterface:
    def queue_srv_event(self, *args, **kwargs):
        pass

    def __getattr__(self, name):
        return lambda *a, **k: None


world = World([], SEED)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * 1000)
world._build_map()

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
names = {id(c): f"AI{i}" for i, c in enumerate(comps)}

# Remember the wood deposit the AI is aiming at, and watch its qty.
last = [0]
for _ in range(int((MINUTES * 60 * 1000) / 300)):
    world.update()
    t = world.time
    if t - last[0] < 20000:
        continue
    last[0] = t
    for c in comps:
        modes = collections.Counter()
        targets = {}
        for u in getattr(c, "_workers", ()) or ():
            orders = getattr(u, "orders", None) or ()
            if not orders:
                modes["idle"] += 1
                continue
            o = orders[0]
            kw = getattr(o, "keyword", "?")
            if kw != "gather":
                modes[kw] += 1
                continue
            tgt = getattr(o, "target", None)
            rtype = getattr(tgt, "resource_type", None)
            mode = getattr(o, "mode", None)
            modes[f"{rtype}:{mode}"] += 1
            if rtype == "resource2":
                key = getattr(tgt, "id", "?")
                targets[key] = (
                    getattr(tgt, "qty", 0) // 1000,
                    getattr(u, "cargo", None),
                    getattr(u, "place", None).id if getattr(u, "place", None) else None,
                    getattr(tgt, "place", None).id if getattr(tgt, "place", None) else None,
                )
        res = [x // 1000 for x in c.resources]
        print(f"t={t//1000:>4}s {names[id(c)]} res={res} modes={dict(modes)}")
        for k, v in targets.items():
            print(f"        wood target {k}: qty={v[0]} cargo={v[1]} worker_at={v[2]} tree_at={v[3]}")
