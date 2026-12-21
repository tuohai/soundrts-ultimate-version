"""AoE2 jl3: log every food spend (what the 500 food went to)."""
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

MAP = ROOT / "mods" / "aoe2" / "multi" / "jl3.txt"
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 26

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

# Log every pay() of food.
_pay = type(comp).pay
spends = []


def patched_pay(self, cost, *a, **k):
    if cost and len(cost) > 2 and cost[2]:
        spends.append((self.world.time, cost[2] / 1000, getattr(self, "_line_nb", None)))
    return _pay(self, cost, *a, **k)


type(comp).pay = patched_pay

last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 60000:
        continue
    last[0] = t
    names = {}
    for u in comp.units:
        n = getattr(u, "type_name", "?")
        names[n] = names.get(n, 0) + 1
    print(f"t={t//1000:5d}s food={comp.resources[2]/1000:7.1f} vils={len(comp._workers)} "
          f"line={comp._line_nb} saving={comp._saving_food_for_age()} "
          f"units={ {k: v for k, v in names.items() if k not in ('frank_villager','peasant')} }")
    for ts, amt, line in spends:
        print(f"        SPEND t={ts//1000:5d}s {amt:.0f} food (line {line})")
    spends.clear()
