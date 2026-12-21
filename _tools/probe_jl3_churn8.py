"""AoE2 jl3: gather-order churn + mode-time accounting per worker."""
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
    p
    for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
][0]

churn = collections.Counter()
_orig_take = Creature.take_order


def take(self, order, *a, **k):
    if getattr(self, "player", None) is comp and order:
        churn[str(order[0])] += 1
    return _orig_take(self, order, *a, **k)


Creature.take_order = take

# time accounting: seconds spent in each (mode, target type) per worker
mode_time = collections.Counter()
prev_state = {}
last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    dt = VIRTUAL_TIME_INTERVAL / 1000.0
    for w in comp._workers:
        o = (getattr(w, "orders", None) or ())
        if not o:
            st = ("idle", None)
        else:
            go = o[0]
            st = (
                getattr(go, "keyword", None),
                getattr(getattr(go, "target", None), "type_name", None),
            )
        old = prev_state.get(id(w))
        if old is not None and old != st:
            mode_time[(old[0], old[1])] += dt
        prev_state[id(w)] = st
    if t - last[0] >= 60000:
        last[0] = t
        print(f"=== t={t//1000}s bank_food={comp.resources[2]/1000:.1f}")
        for st, n in churn.most_common(8):
            print(f"    orders {st}: {n}")
        churn.clear()
        for (kw, tt), n in sorted(mode_time.items(), key=lambda x: -x[1])[:10]:
            print(f"    time {kw}/{tt}: {n:.0f}s")
        mode_time.clear()
