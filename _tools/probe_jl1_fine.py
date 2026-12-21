"""AoE2 jl1: fine-grained farm + wood trace."""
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

MAP = ROOT / "mods" / "aoe2" / "multi" / (sys.argv[2] if len(sys.argv) > 2 else "jl1.txt")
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
target = comps[0]

last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] >= 15000:
        last[0] = t
        farms = [u for u in target.units if getattr(u, "auto_cultivate", 0)]
        fs = " ".join(
            f"#{f.id}[{f.resource_qty/1000:.0f} prod={int(getattr(f,'is_producing',False))} "
            f"mode={getattr(f,'current_production_mode',None)}]"
            for f in farms
        )
        # worker modes
        modes = {}
        for u in target._workers:
            go = target._worker_gather_order(u)
            if go is None:
                k = "nogather"
            else:
                k = f"r{target._target_resource_index(getattr(go,'target',None))}:{getattr(go,'mode',None)}"
            modes[k] = modes.get(k, 0) + 1
        print(f"t={t//1000}s food={target.resources[2]/1000:.0f} wood={target.resources[1]/1000:.0f} "
              f"farms({len(farms)}) {fs}")
        print(f"    modes={modes} replant={target._cultivate_missing_wood()} "
              f"keepfarms={target._should_keep_farms_producing()}")
