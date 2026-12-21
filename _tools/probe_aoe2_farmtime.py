"""AoE2 jl3: measure the *effective* per-villager food rate from a farm.

``gather_rate farm 0.32`` means 0.32 food/sec, i.e. ~19 food/min per
villager.  With 6 villagers on farms that would be ~115 food/min, so the
500-food feudal click should take ~4.5 minutes.  This probe measures what
actually happens and where the time goes (walking vs. gathering).
"""
from __future__ import annotations

import logging
import os
import sys
import warnings
from collections import Counter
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
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 20
SEED = int(sys.argv[3]) if len(sys.argv) > 3 else 42
WHICH = int(sys.argv[4]) if len(sys.argv) > 4 else 1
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
players = list(world.players)
comps = [
    p for p in players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]
target = comps[WHICH]
print(f"watching {getattr(target, 'faction', '?')}")

# Count gather-mode time per worker to see walking vs gathering split.
mode_time = Counter()
last_t = [world.time]
prev_mode = {}


def _wkey(w):
    return id(w)


for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    now = world.time
    dt = now - last_t[0]
    if dt > 0:
        for w in target._workers:
            k = _wkey(w)
            o = w.orders[0] if w.orders else None
            if o is None:
                m = "idle"
            else:
                kw = getattr(o, "keyword", None)
                m = getattr(o, "mode", None) or kw
                if kw == "gather":
                    m = f"gather:{getattr(o, 'mode', None)}"
            mode_time[m] += dt
        last_t[0] = now
    # sample every 60s
    if now % 60000 < VIRTUAL_TIME_INTERVAL:
        farms = [
            (getattr(u, "resource_qty", 0) // 1000, getattr(u, "current_production_mode", None))
            for u in target.units
            if getattr(u, "type_name", "") == "farm"
        ]
        workers = target._workers
        on_farm = 0
        for w in workers:
            o = w.orders[0] if w.orders else None
            if o is None or getattr(o, "keyword", None) != "gather":
                continue
            t = getattr(o, "target", None)
            if getattr(t, "type_name", None) == "farm":
                on_farm += 1
        print(f"t={now//1000:>4}s food={target.resources[2]//1000} farms={farms} "
              f"workers={len(workers)} on_farm={on_farm}")

print()
print("=== worker time by mode (seconds) ===")
total = sum(mode_time.values()) or 1
for m, v in mode_time.most_common():
    print(f"  {m:>28}: {v/1000:8.1f}s  {100.0*v/total:5.1f}%")
