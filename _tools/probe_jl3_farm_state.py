"""AoE2 jl3: why do the farms stay empty (0 food)?

The AIs bank food but the farms never produce: either they are never
replanted (no wood) or they are never harvested (no villagers on them).
"""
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
for faction, alliance in [("franks", "2"), ("britons", "3")]:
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

last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 60000:
        continue
    last[0] = t
    for c in comps:
        res_ = list(getattr(c, "resources", ()) or ())
        farms = []
        for u in getattr(c, "units", ()) or ():
            if getattr(u, "type_name", "") != "farm":
                continue
            farms.append(
                (
                    getattr(u, "resource_qty", 0) // 1000,
                    getattr(u, "current_production_mode", None),
                    getattr(u, "is_producing", False),
                    len(getattr(u, "orders", ()) or ()),
                )
            )
        # How many villagers are on a farm / wood / gold / other?
        jobs = {"food": 0, "wood": 0, "gold": 0, "other": 0}
        for w in getattr(c, "_workers", ()) or ():
            go = c._worker_gather_order(w)
            tgt = getattr(go, "target", None) if go is not None else None
            idx = c._target_resource_index(tgt) if tgt is not None else None
            if idx == 2:
                jobs["food"] += 1
            elif idx == 1:
                jobs["wood"] += 1
            elif idx == 0:
                jobs["gold"] += 1
            else:
                jobs["other"] += 1
        try:
            cultivate = c._cultivate_missing_wood()
            fb = c._food_building_wood_need()
            keep = c._should_keep_farms_producing()
            kl = c._keep_lumberjacks()
            reserve = c._plan_expensive_wood_reserve(ignore_age_defer=True)
            cap = c._wood_gather_worker_cap(len(getattr(c, "_workers", ()) or ()))
        except Exception as exc:
            cultivate = fb = keep = kl = reserve = cap = f"EXC {exc}"
        print(
            f"t={t//1000:5d}s {getattr(c,'faction','?'):>8} line={c._line_nb:3d} "
            f"res={[round(x/1000) for x in res_[:3]]} jobs={jobs} "
            f"farms(qty,mode,prod,orders)={farms}"
        )
        print(
            f"        cultivate_wood={cultivate} food_bld_wood={fb} keep_farms={keep} "
            f"keep_lumb={kl} reserve={reserve} wood_cap={cap}"
        )
    print()
