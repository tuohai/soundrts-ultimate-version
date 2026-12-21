"""AoE2 jl1: trace food accumulation and the feudal click."""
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
    from soundrts.worldclient import DummyClient
    from soundrts.worldplayercomputer import Computer

sys.argv = saved

logging.disable(logging.WARNING)
config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()

MAP = ROOT / "mods" / "aoe2" / "multi" / "jl1.txt"
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 12

world = World([], 42)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * 1000)
world._build_map()

clients = []
for faction, alliance in [("britons", "1"), ("franks", "2")]:
    c = DummyClient("intermediate")
    c.faction = faction
    c.alliance = alliance
    clients.append(c)
world.populate_map(clients, random_starts=False, equivalents=True)

comps = [
    p for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]

last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] >= 60000:
        last[0] = t
        for c in comps:
            nw = max(1, len(getattr(c, "_workers", ()) or ()))
            rows = []
            for u in getattr(c, "_workers", ()) or ():
                go = c._worker_gather_order(u)
                if go is None:
                    rows.append("idle")
                else:
                    tg = getattr(go, "target", None)
                    tn = getattr(tg, "type_name", type(tg).__name__)
                    rows.append(f"r{c._target_resource_index(tg)}:{tn}#{getattr(tg,'id','?')}")
            upg = list(getattr(c, "upgrades", []) or [])
            print(f"t={t//1000}s {c.faction} nw={nw} res={list(c.resources)} "
                  f"upg={upg} saving={c._saving_food_for_age()} ageupfood={c._age_up_needs_food()}")
            print("    " + " | ".join(rows))
