"""AoE2 jl3: can a villager actually gather from a farm? And why not?"""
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
    from soundrts.worldunit.worldworker import Worker
sys.argv = saved

logging.disable(logging.WARNING)
config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()

MAPNAME = sys.argv[1] if len(sys.argv) > 1 else "jl3.txt"
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 8
SEED = int(sys.argv[3]) if len(sys.argv) > 3 else 42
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

comps = [
    p
    for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]

last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 120000:
        continue
    last[0] = t
    print(f"===== t={t // 1000}s =====")
    for c in comps:
        farms = [
            u for u in getattr(c, "units", ()) or ()
            if getattr(u, "type_name", "") == "farm"
        ]
        workers = list(getattr(c, "_workers", ()) or ())
        if not farms or not workers:
            print(f"  {getattr(c, 'faction', '?')}: n_farms={len(farms)} n_w={len(workers)}")
            continue
        f = farms[0]
        w = workers[0]
        print(f"  {getattr(c, 'faction', '?')}: n_farms={len(farms)} "
              f"farm_qty={getattr(f, 'resource_qty', 0)} "
              f"farm_res_type={getattr(f, 'resource_type', None)} "
              f"farm_place_danger={c.square_is_dangerous(getattr(f, 'place', None))}")
        print(f"      can_gather_target={Worker._can_gather_target(w, f)} "
              f"terrain_ok={Worker._gather_terrain_ok_for_unit(w, f)} "
              f"stand_place={Worker.gather_stand_place(w, f)}")
        bt = c._gatherable_building_targets(w)
        print(f"      gatherable_building_targets={[getattr(x,'type_name','?') for x in bt]}")
        # ratio for food
        print(f"      need_ratio food={c._resource_need_ratio(2)} "
              f"wood={c._resource_need_ratio(1)} gold={c._resource_need_ratio(0)}")
        print(f"      low_thr food={c._resource_low_threshold(2)}")
        cands = []
        for o in c._known_ok_deposits():
            try:
                if c._worker_can_gather_deposit(w, o) and Worker._gather_terrain_ok_for_unit(w, o):
                    cands.append((getattr(o, "type_name", "?"), getattr(o, "qty", None)))
            except Exception:
                pass
        print(f"      deposit_candidates={cands[:8]}")
