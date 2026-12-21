"""AoE2 jl3: trace the gather planner (missing resources + worker caps)."""
from __future__ import annotations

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
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 6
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
target = comps[-1]

_orig_send = Computer._send_workers_toward_resources
_orig_missing = Computer.missing_resources
_orig_cult = Computer._cultivate_missing_wood
_log = []


def send(self, resource_indices, max_workers=None):
    if self is target:
        counts = {0: 0, 1: 0, 2: 0}
        for u in getattr(self, "_workers", ()) or ():
            for o in getattr(u, "orders", None) or ():
                if getattr(o, "keyword", None) == "gather":
                    idx = self._target_resource_index(o.target)
                    if idx in counts:
                        counts[idx] += 1
        _log.append(
            (
                world.time,
                tuple(resource_indices),
                dict(counts),
                self._wood_gather_worker_cap(len(getattr(self, "_workers", ()) or ())),
                self._keep_lumberjacks(),
                self._age_up_needs_food(),
                self._has_startable_plan_production_building(),
                self._plan_expensive_wood_reserve(ignore_age_defer=True),
                self._cultivate_missing_wood(),
                self._plan_unit_gold_need(),
            )
        )
    return _orig_send(self, resource_indices, max_workers)


def missing(self, cost):
    m = _orig_missing(self, cost)
    if self is target:
        _log.append((world.time, "MISSING", tuple(cost), tuple(m)))
    return m


Computer._send_workers_toward_resources = send
Computer.missing_resources = missing

for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()

print("=== send traces (target AI) ===")
for e in _log:
    if e[1] == "MISSING":
        continue
    t, idxs, counts, cap, keepLJ, needsFood, startable, reserve, cultw, goldneed = e
    print(
        f"t={t//1000:>5}s req={idxs} on_gold/wood/food={counts.get(0,0)}/{counts.get(1,0)}/{counts.get(2,0)} "
        f"woodcap={cap} keepLJ={keepLJ} needsFood={needsFood} startable={startable} "
        f"reserve={reserve} cultw={cultw} goldneed={goldneed}"
    )

print()
print("=== missing_resources calls ===")
seen = 0
for e in _log:
    if e[1] != "MISSING":
        continue
    print(f"t={e[0]//1000}s cost={e[2]} missing={e[3]}")
    seen += 1
    if seen > 40:
        break
