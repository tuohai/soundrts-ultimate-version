"""AoE2 jl3: does the stalled-plan fallback production fire?

The AoE2 intermediate plan sits on ``get 6 militia`` for minutes because
the AI is saving food for the 500-food feudal click.  The fallback
production should train militia from the barracks in the meantime.
"""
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
sys.argv = [saved[0]]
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
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 12
SEED = int(sys.argv[3]) if len(sys.argv) > 3 else 42
MAP = ROOT / "mods" / "aoe2" / "multi" / MAPNAME

world = World([], SEED)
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
for faction, alliance in [("franks", "2"), ("britons", "3"), ("franks", "4")]:
    c = DummyClient("intermediate")
    c.faction = faction
    c.alliance = alliance
    clients.append(c)
world.populate_map(clients, random_starts=False, equivalents=True)

comps = [
    p for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]

stats = {"fallback": 0, "backfill": 0}
_orig_fb = Computer._fallback_train_army_when_plan_stalled
_orig_bf = Computer._ensure_missing_requirement_buildings


def fb(self):
    r = _orig_fb(self)
    if r:
        stats["fallback"] += 1
    return r


def bf(self):
    r = _orig_bf(self)
    if r:
        stats["backfill"] += 1
    return r


Computer._fallback_train_army_when_plan_stalled = fb
Computer._ensure_missing_requirement_buildings = bf

last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 180000:
        continue
    last[0] = t
    for i, c in enumerate(comps):
        army = [
            getattr(u, "type_name", "?")
            for u in c.units
            if not getattr(u, "is_a_building", False)
            and getattr(u, "type_name", "") not in (
                "peasant", "frank_villager", "sheep", "scout_cavalry",
            )
        ]
        print(f"t={t//1000}s AI[{i}] {c.faction:>8} line={c._line_nb} "
              f"plan={c._plan[c._line_nb]!r} army={army} "
              f"res={[int(x) for x in c.resources]}")

print(f"\nfallback fired {stats['fallback']} times, backfill {stats['backfill']} times")
