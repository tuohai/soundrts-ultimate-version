"""AoE2 jl3: trace every stop/gather re-task in _send_workers_toward_resources."""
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
    from soundrts.worldunit.worldcreature import Creature

sys.argv = saved

logging.disable(logging.WARNING)
config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()

MAP = ROOT / "mods" / "aoe2" / "multi" / "jl3.txt"
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 8

world = World([], 42)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * 1000)
world._build_map()


class _StubInterface:
    def queue_srv_event(self, *a, **k):
        pass

    def __getattr__(self, name):
        return lambda *a, **k: None


human = DirectClient("idle_human", None)
human.faction = "britons"
human.alliance = "1"
human.interface = _StubInterface()
clients = [human]
for faction, alliance in [("franks", "2")]:
    c = DummyClient("intermediate")
    c.faction = faction
    c.alliance = alliance
    clients.append(c)
world.populate_map(clients, random_starts=False, equivalents=True)

comp = [
    p for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
][0]

_orig = Creature.take_order
ACTIVE = [False]
LOG = []


def _tgt(o):
    if o is None:
        return "-"
    tn = getattr(o, "type_name", None)
    if tn is None:
        tn = type(o).__name__
    return f"{tn}#{getattr(o, 'id', '?')}"


def take(self, order, *a, **k):
    if ACTIVE[0] and getattr(self, "player", None) is comp and order:
        st = traceback.extract_stack()
        frames = [f"{fr.name}:{fr.lineno}" for fr in st[:-1]
                  if "worldplayercomputer" in (fr.filename or "")]
        old_g = None
        for o in getattr(self, "orders", None) or ():
            if getattr(o, "keyword", None) == "gather":
                old_g = o
                break
        LOG.append((str(order[0]), _tgt(getattr(old_g, "target", None)),
                    order[1] if len(order) > 1 else None,
                    tuple(frames[-2:]), getattr(self, "id", None)))
    return _orig(self, order, *a, **k)


Creature.take_order = take

last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    ACTIVE[0] = True
    world.update()
    ACTIVE[0] = False
    t = world.time
    if t - last[0] >= 60000:
        last[0] = t
        print(f"=== t={t//1000}s food={comp.resources[2]/1000:.1f}")
        agg = collections.Counter()
        for kw, oldg, newt, frames, uid in LOG:
            if kw in ("stop", "gather"):
                agg[(kw, oldg, newt, frames)] += 1
        for key, n in agg.most_common(8):
            print(f"    {n:5d} {key}")
        LOG.clear()
