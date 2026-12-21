"""AoE2 jl3: classify gather re-issues (old target -> new target)."""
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
    p
    for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]

from soundrts.worldunit.worldcreature import Creature  # noqa: E402

_orig = Creature.take_order
pairs = collections.Counter()
sites = collections.Counter()


def _t(o):
    if o is None:
        return None
    return getattr(o, "type_name", None) or getattr(o, "resource_type", None)


def take_order(self, order, *a, **kw):
    try:
        if order and order[0] == "gather":
            old = None
            for o in (getattr(self, "orders", None) or ()):
                if getattr(o, "keyword", None) == "gather":
                    old = o
                    break
            if old is not None:
                _pl = getattr(self, "player", None)
                _new = _pl.get_object_by_id(order[1]) if _pl is not None else None
                _oldt = getattr(old, "target", None)
                _same = _oldt is not None and _new is not None and getattr(_oldt, "id", None) == getattr(_new, "id", None)
                _mod = getattr(old, "mode", None)
                _acc = getattr(old, "_cont_accum", None)
                pairs[(_t(_oldt), _t(_new), "SAME" if _same else "DIFF", _mod, round(float(_acc or 0) / 1000, 1))] += 1
                st = traceback.extract_stack()
                # frame 3 = the caller of take_order's caller
                sig = " <- ".join(
                    f"{f.filename.split('/')[-1]}:{f.lineno}:{f.name}" for f in st[-4:-1]
                )
                sites[sig] += 1
            else:
                pairs[("FRESH", None)] += 1
    except Exception as e:
        pairs[("ERR", repr(e))] += 1
    return _orig(self, order, *a, **kw)


Creature.take_order = take_order

for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()

print("re-issue target pairs:")
for k, v in pairs.most_common(20):
    print(f"   {k}: {v}")
print("call sites:")
for k, v in sites.most_common(10):
    print(f"   {v:5d}  {k}")
