"""AoE2 jl3: does letting the villager count grow fix the 500-food bank?"""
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
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 20

BLOCK_SOLDIERS = os.environ.get("BLOCK_SOLDIERS", "1") == "1"
MAX_VILS = int(os.environ.get("MAX_VILS", "0"))

if BLOCK_SOLDIERS:
    _orig_get = Computer.get

    def patched_get(self, nb, type):
        name = type if isinstance(type, str) else getattr(type, "__name__", "")
        if name in ("militia", "scout_cavalry", "aoe_knight", "throwing_axeman",
                    "battering_ram", "mangonel", "aoe_archer"):
            return False
        return _orig_get(self, nb, type)

    Computer.get = patched_get

if MAX_VILS:
    _orig_hold = Computer._should_hold_extra_workers

    def patched_hold(self, n_workers, worker_type):
        if n_workers >= MAX_VILS:
            return True
        return False

    Computer._should_hold_extra_workers = patched_hold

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

last = [0]
prev = [None]
feudal_at = [None]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if feudal_at[0] is None and "feudal_age" in (getattr(comp, "upgrades", None) or []):
        feudal_at[0] = t
    if t - last[0] < 60000:
        continue
    last[0] = t
    food = comp.resources[2] / 1000
    rate = ""
    if prev[0] is not None:
        rate = f" (+{food - prev[0]:.0f}/min)"
    prev[0] = food
    farms = [(f.place.id, getattr(f, "resource_qty", 0) / 1000)
             for f in comp.units if getattr(f, "type_name", "") == "farm"]
    print(f"t={t//1000:5d}s food={food:7.1f}{rate} vils={len(comp._workers)} "
          f"wood={comp.resources[1]/1000:.0f} farms={farms} line={comp._line_nb}")
print("feudal_at:", feudal_at[0], "=", (feudal_at[0] or 0) / 1000 / 60, "min")
