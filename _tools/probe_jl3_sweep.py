"""AoE2 jl3: sweep the wood-crew cap and see how fast 500 food is banked."""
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

WOOD_CAP = int(os.environ.get("WOOD_CAP", "0"))
MAX_VILS = int(os.environ.get("MAX_VILS", "0"))

if WOOD_CAP:
    def patched_cap(self, n_workers):
        return WOOD_CAP
    Computer._wood_gather_worker_cap = patched_cap

if MAX_VILS:
    def patched_hold(self, n_workers, worker_type):
        return n_workers >= MAX_VILS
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
feudal_at = [None]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if feudal_at[0] is None and "feudal_age" in (getattr(comp, "upgrades", None) or []):
        feudal_at[0] = t
    if t - last[0] < 120000:
        continue
    last[0] = t
    jobs = {}
    for w in comp._workers:
        o = (getattr(w, "orders", None) or ())
        key = "idle"
        for oo in o:
            kw = getattr(oo, "keyword", None)
            if kw == "gather":
                key = "g:" + str(getattr(getattr(oo, "target", None), "type_name", "?"))
                break
            if kw:
                key = kw
                break
        jobs[key] = jobs.get(key, 0) + 1
    print(f"t={t//1000:5d}s food={comp.resources[2]/1000:7.1f} vils={len(comp._workers)} "
          f"wood={comp.resources[1]/1000:.0f} jobs={jobs}")
print("WOOD_CAP=", WOOD_CAP, "MAX_VILS=", MAX_VILS,
      "feudal_at:", (feudal_at[0] or 0) / 1000 / 60, "min")
