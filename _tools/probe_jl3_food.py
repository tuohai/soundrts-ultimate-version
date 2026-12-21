"""AoE2 jl3: food flow — bank vs consumption vs production."""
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

MAP = ROOT / "mods" / "aoe2" / "multi" / "jl3.txt"
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 12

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
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 30000:
        continue
    last[0] = t
    bank = comp.resources[2]
    used = getattr(comp, "used_food", 0)
    avail = getattr(comp, "available_food", 0)
    farms = [
        u for u in comp.units if getattr(u, "type_name", "") == "farm"
    ]
    fq = [getattr(u, "resource_qty", 0) for u in farms]
    farmers = sum(
        1
        for w in comp._workers
        for o in (getattr(w, "orders", None) or ())
        if getattr(o, "keyword", None) == "gather"
        and getattr(getattr(o, "target", None), "type_name", "") == "farm"
    )
    line = (
        f"t={t//1000:4d}s bank={bank/1000:7.1f} used={used/1000:6.1f} "
        f"avail={avail/1000:7.1f} farms={len(farms)} fq={fq} farmers={farmers} "
        f"vils={len(comp._workers)} line_nb={getattr(comp,'_line_nb',None)}"
    )
    if prev[0] is not None:
        line += f"  d_bank={(bank - prev[0][0])/1000:+.1f} d_used={(used - prev[0][1])/1000:+.1f}"
    prev[0] = (bank, used)
    print(line)
