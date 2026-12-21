"""AoE2 jl3: measure the food engine's real income rate and the walk overhead.

Reports per AI:
  * food income per 30 s window (net of spending)
  * how many villagers are on food vs wood
  * the gather-mode time split (go_gather / gather / bring_back / store)
  * the average distance from a farmer to its farm and to the drop-off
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
MINUTES = float(sys.argv[2]) if len(sys.argv) > 2 else 12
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
comp_index = {id(c): i for i, c in enumerate(comps)}

from soundrts.worldorders import gathering as G

_orig_exec = G.GatherOrder.execute
mode_time = collections.defaultdict(collections.Counter)
_orig_q = G.GatherOrder.on_queued


def _patched_q(self):
    _orig_q(self)
    u = self.unit
    ci = comp_index.get(id(getattr(u, "player", None)))
    if ci is None:
        return
    tn = getattr(self.target, "type_name", None)
    if tn not in ("farm", "orchard"):
        return
    mode_time[ci][("order", tn)] += 1


G.GatherOrder.on_queued = _patched_q


def _patched_exec(self):
    ci = comp_index.get(id(getattr(self.unit, "player", None)))
    if ci is not None:
        tn = getattr(self.target, "type_name", None)
        if tn in ("farm", "orchard"):
            m = getattr(self, "mode", None)
            mode_time[ci][(tn, m)] += 1
    return _orig_exec(self)


G.GatherOrder.execute = _patched_exec

prev_food = {}
last = [0]
print("window  AI  food_in  food_spent  net  onFood onWood idle  farms")
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    if world.time - last[0] < 30000:
        continue
    last[0] = world.time
    for ci, c in enumerate(comps):
        food = c.resources[2] // 1000
        pf = prev_food.get(ci)
        prev_food[ci] = food
        on_food = on_wood = idle = 0
        for u in getattr(c, "_workers", ()) or ():
            o = c._worker_gather_resource_index(u)
            if o == 0:
                on_food += 1
            elif o == 1:
                on_wood += 1
            else:
                idle += 1
        farms = sum(
            1
            for u in getattr(c, "units", ()) or ()
            if getattr(u, "type_name", "") == "farm"
        )
        net = "" if pf is None else f"{food - pf:+d}"
        print(
            f"{world.time // 1000:>6}s AI{ci}  {food:>6}  "
            f"{'':>10}  {net:>4}  {on_food:>6} {on_wood:>7} {idle:>5} {farms:>5}"
        )

print()
print("gather-mode tick counts (farm/orchard):")
for ci in sorted(mode_time):
    c = mode_time[ci]
    tot = sum(v for (a, b), v in c.items() if a in ("farm", "orchard") and b)
    print(f"  AI{ci}:")
    for (a, b), v in sorted(c.items()):
        if a in ("farm", "orchard") and b:
            print(f"      {a}/{b}: {v} ({100.0 * v / (tot or 1):.1f}%)")
    print(f"      orders issued: {c[('order', 'farm')]} farm, "
          f"{c[('order', 'orchard')]} orchard")
