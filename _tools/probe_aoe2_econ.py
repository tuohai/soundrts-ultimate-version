"""AoE2 jl3: per-minute economy trace for the intermediate AIs.

Reports resource totals, worker assignment counts (wood/food/gold), farm
count and farm production state, so we can see exactly what starves the
food/wood economy.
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

MAPNAME = sys.argv[1] if len(sys.argv) > 1 else "jl3.txt"
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 20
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


def _order_target(u):
    """Return the deposit type name a worker is gathering, or None."""
    for o in getattr(u, "orders", None) or ():
        if getattr(o, "keyword", None) == "gather":
            tgt = getattr(o, "target", None)
            tn = getattr(tgt, "type_name", None)
            if tn:
                return tn
    return None


def _is_worker(u):
    tn = getattr(u, "type_name", "?")
    return (
        tn == "peasant"
        or "villager" in tn
        or "herdsman" in tn
        or tn in ("sheep", "wolf", "boar", "deer")
    )


for c in comps:
    print(f"=== {getattr(c, 'faction', '?')} id={c.id}")
    print(f"{'min':>4} {'gold':>5} {'wood':>5} {'food':>5} {'line':>4} "
          f"{'w_wood':>6} {'w_food':>6} {'w_gold':>6} {'farms':>5} "
          f"{'farmprod':>8} {'farmqty':>8} {'keepF':>5} {'cap':>4}")

last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 60000:
        continue
    last[0] = t
    for c in comps:
        r = getattr(c, "resources", ())
        gold = r[0] // 1000 if len(r) > 0 else 0
        wood = r[1] // 1000 if len(r) > 1 else 0
        food = r[2] // 1000 if len(r) > 2 else 0
        ww = wf = wg = 0
        farms = 0
        farmprod = 0
        farmqty = 0
        for u in getattr(c, "units", ()) or ():
            tn = getattr(u, "type_name", "?")
            if _is_worker(u):
                tgt = _order_target(u)
                if tgt and "gold" in tgt:
                    wg += 1
                elif tgt and ("tree" in tgt or "wood" in tgt or "forest" in tgt):
                    ww += 1
                elif tgt:
                    wf += 1
            elif tn == "farm":
                farms += 1
                if getattr(u, "is_producing", False):
                    farmprod += 1
                farmqty += getattr(u, "resource_qty", 0) // 1000
        try:
            keep = c._should_keep_farms_producing()
        except Exception:
            keep = "?"
        try:
            cap = c._wood_gather_worker_cap()
        except Exception:
            cap = "?"
        tgts = {}
        for u in getattr(c, "units", ()) or ():
            if _is_worker(u):
                tg = _order_target(u)
                tn = getattr(tg, "type_name", "?") if tg is not None else None
                kw = None
                for o in getattr(u, "orders", None) or ():
                    if getattr(o, "keyword", None) == "gather":
                        kw = getattr(o, "mode", None)
                tgts[f"{tn}/{kw}"] = tgts.get(f"{tn}/{kw}", 0) + 1
        print(f"{t//60000:>4} {gold:>5} {wood:>5} {food:>5} "
              f"{getattr(c, '_line_nb', '?'):>4} {ww:>6} {wf:>6} {wg:>6} "
              f"{farms:>5} {farmprod:>8} {farmqty:>8} {str(keep):>5} {str(cap):>4} {tgts}")
    print()
