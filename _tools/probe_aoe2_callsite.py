"""AoE2 jl3: capture the CALL SITE of every gather order the AI issues.

The thrashing worker got ~11 gather orders in a single AI turn, alternating
farm <-> wood.  This probe records the nearest interesting stack frame so we
can see which AI pass is responsible.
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
MINUTES = float(sys.argv[2]) if len(sys.argv) > 2 else 8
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
comp_of = {}
for ci, c in enumerate(comps):
    for u in getattr(c, "units", ()) or ():
        comp_of[id(u)] = ci

from soundrts.worldunit.world_order import CreatureOrders

_orig_take = CreatureOrders.take_order
calls = []


def _interesting_frames():
    out = []
    for fr in traceback.extract_stack():
        fn = fr.filename
        if "worldplayercomputer" in fn:
            out.append(f"{Path(fn).name}:{fr.lineno} {fr.name}")
    return out[-4:]


def _patched_take(self, order, *a, **kw):
    ci = comp_of.get(id(self))
    if ci is not None and isinstance(order, (list, tuple)) and order and order[0] == "gather":
        try:
            tgt = self.player.get_object_by_id(order[1]) if len(order) > 1 else None
        except Exception:
            tgt = None
        calls.append(
            (
                world.time,
                ci,
                getattr(tgt, "type_name", None),
                tuple(_interesting_frames()),
            )
        )
    return _orig_take(self, order, *a, **kw)


CreatureOrders.take_order = _patched_take

for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()

print(f"=== {MAPNAME} {MINUTES}min : {len(calls)} gather orders ===")
by_site = collections.Counter()
for t, ci, tn, frames in calls:
    by_site[(ci, tn, frames)] += 1
for (ci, tn, frames), n in by_site.most_common(25):
    print(f"[{n:>4}x] AI{ci} target={tn}")
    for fr in frames:
        print(f"          {fr}")
