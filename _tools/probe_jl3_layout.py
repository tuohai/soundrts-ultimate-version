"""AoE2 jl3: where are the TC / mill / farms, and how far are they?"""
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


def sqinfo(place):
    return f"{place.id}({getattr(place,'x',None)},{getattr(place,'y',None)})"


last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 60000:
        continue
    last[0] = t
    tc = next((u.place for u in comp.units if getattr(u, "type_name", "") == "town_center"), None)
    bld = []
    for u in comp.units:
        if not getattr(u, "is_a_building", False):
            continue
        tn = getattr(u, "type_name", "?")
        if tn in ("town_center", "house"):
            continue
        d = ""
        if tc is not None:
            try:
                d = f"d={u.place.shortest_path_distance_to(tc)}"
            except Exception:
                d = "d=?"
        bld.append((tn, sqinfo(u.place), d,
                    getattr(u, "resource_qty", None)))
    print(f"t={t//1000:5d}s TC={sqinfo(tc) if tc else None} res="
          f"{[round(x/1000) for x in comp.resources[:3]]} buildings={bld}")
