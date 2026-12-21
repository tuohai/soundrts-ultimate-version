"""AoE2 jl3: dump the worker-assignment caps/counts each AI turn."""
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

# Wrap _send_workers_toward_resources to log the caps it computed.
from soundrts.worldplayercomputer import Computer as C  # noqa: E402

_orig_send = C._send_workers_toward_resources
log = []


def _send(self, resource_indices, max_workers=None):
    n_w = max(1, len(getattr(self, "_workers", ()) or ()))
    before = collections.Counter()
    for u in getattr(self, "_workers", ()) or ():
        o = getattr(u, "orders", None) or ()
        kw = getattr(o[0], "keyword", None) if o else None
        if kw == "gather":
            before[self._target_resource_index(getattr(o[0], "target", None))] += 1
        else:
            before[None] += 1
    log.append(
        (
            self.id,
            self.world.time,
            tuple(resource_indices or ()),
            max_workers,
            n_w,
            dict(before),
            self._wood_gather_worker_cap(n_w),
            self._dark_age_food_outranks_wood(),
            self._age_up_needs_food(),
            self._saving_food_for_age(),
        )
    )
    return _orig_send(self, resource_indices, max_workers)


C._send_workers_toward_resources = _send

for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()

# print a sample per AI (first 40 calls)
by_id = collections.defaultdict(list)
for row in log:
    by_id[row[0]].append(row)

for pid, rows in by_id.items():
    print(f"=== player {pid}: {len(rows)} calls")
    for row in rows[:26]:
        print(
            "  t=%5d idx=%s max=%s nw=%s counts=%s woodcap=%s foodout=%s ageneeds=%s saving=%s"
            % row[1:]
        )
