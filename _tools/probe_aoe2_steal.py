"""AoE2 jl3: instrument _send_workers_toward_resources internals.

Print, for each call: the caps, the initial counts, and for every worker
whether it was STOLEN (re-tasked to a different resource) or left alone.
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

from soundrts.worldplayercomputer import Computer as C

_orig = C._send_workers_toward_resources
_log = []
VERBOSE = False


def _patched(self, resource_indices, max_workers=None):
    ci = None
    for k, c in enumerate(comps):
        if c is self:
            ci = k
            break
    if ci is None:
        return _orig(self, resource_indices, max_workers)
    n_w = max(1, len(getattr(self, "_workers", ()) or ()))
    before = {}
    for u in getattr(self, "_workers", ()) or ():
        o = getattr(u, "orders", None) or ()
        if o and getattr(o[0], "keyword", None) == "gather":
            before[id(u)] = self._target_resource_index(o[0].target)
        else:
            before[id(u)] = None
    res = _orig(self, resource_indices, max_workers)
    after = {}
    for u in getattr(self, "_workers", ()) or ():
        o = getattr(u, "orders", None) or ()
        if o and getattr(o[0], "keyword", None) == "gather":
            after[id(u)] = self._target_resource_index(o[0].target)
        else:
            after[id(u)] = None
    steals = []
    for uid, b in before.items():
        a = after.get(uid)
        if b != a and a is not None:
            steals.append((b, a))
    _log.append(
        (
            world.time,
            ci,
            tuple(resource_indices),
            n_w,
            self._wood_gather_worker_cap(n_w),
            self._age_up_needs_food(),
            self._saving_food_for_age(),
            self._keep_lumberjacks(),
            tuple(steals),
        )
    )
    return res


C._send_workers_toward_resources = _patched

for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()

print(f"=== {MAPNAME} {MINUTES}min : {len(_log)} calls ===")
steal_total = collections.Counter()
for t, ci, idx, n_w, wcap, aneeds, saving, keep, steals in _log:
    for b, a in steals:
        steal_total[(b, a)] += 1
print("steal (from -> to) totals:", dict(steal_total))
print()
print("calls that stole something (first 40):")
shown = 0
for t, ci, idx, n_w, wcap, aneeds, saving, keep, steals in _log:
    if not steals:
        continue
    shown += 1
    if shown > 40:
        break
    print(
        f"  t={t // 1000:>4}s AI{ci} idx={idx} n_w={n_w} wood_cap={wcap}"
        f" age_needs_food={aneeds} saving={saving} keep_lumber={keep}"
        f" steals={steals}"
    )
