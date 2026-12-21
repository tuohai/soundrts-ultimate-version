"""Deep jl3 probe: per-minute internal AI decision state.

Prints, for every intermediate AI: the current plan line, the defer decision
for each get token, the owned production buildings, the food-engine buildings
(farm/mill), the gather targets of every worker and the resource-need ratios.
"""
from __future__ import annotations

import os
import sys
import warnings
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

saved = sys.argv
sys.argv = [saved[0] if saved else "probe"]
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    from soundrts import config
    from soundrts.definitions import VIRTUAL_TIME_INTERVAL, rules
    from soundrts.lib.nofloat import PRECISION as P
    from soundrts.lib.resource import res
    from soundrts.world import World
    from soundrts.worldclient import DummyClient
    from soundrts.worldplayercomputer import Computer
sys.argv = saved

config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()

MAP = ROOT / "mods" / "aoe2" / "multi" / "jl3.txt"
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 16

world = World([], 42)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * P)
world._build_map()

clients = []
for i, fac in enumerate(["britons", "franks", "chinese", "mongols"], start=1):
    c = DummyClient("intermediate")
    c.faction = fac
    c.alliance = str(i)
    clients.append(c)
world.populate_map(clients, random_starts=False, equivalents=True)

comps = [
    p
    for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]

MAKERS = ("barracks", "archery_range", "stable", "blacksmith", "mill",
          "town_center", "farm", "lumber_mill", "mining_town")


def counts(c, names):
    out = {}
    for n in names:
        try:
            out[n] = c.nb(n)
        except Exception:
            out[n] = "?"
    return out


def worker_targets(c):
    d = {}
    for u in list(getattr(c, "_workers", []) or []):
        o = (getattr(u, "orders", None) or ())
        if not o:
            k = "none"
        else:
            t = getattr(o[0], "target", None)
            k = getattr(t, "resource_type", None) or getattr(t, "type_name", "?")
        d[k] = d.get(k, 0) + 1
    return d


last = -1
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    minute = int(world.time / 60000)
    if minute == last:
        continue
    last = minute
    for c in comps:
        try:
            line = c._plan[c._line_nb]
        except Exception:
            line = "?"
        toks = []
        if line.startswith("get "):
            for tok in line.split()[1:]:
                if tok.isdigit():
                    continue
                try:
                    d = c._defer_plan_get_token(tok)
                except Exception as e:
                    d = f"ERR{e}"
                toks.append(f"{tok}:{'DEFER' if d else 'ok'}")
        try:
            saving = c._saving_food_for_age()
        except Exception:
            saving = "?"
        try:
            ratios = {i: round(c._resource_need_ratio(i), 2) for i in range(3)}
        except Exception:
            ratios = {}
        print(
            f"t={minute:3d}m {c.faction:9s} f={c.resources[2]//P:4d} "
            f"w={c.resources[1]//P:4d} g={c.resources[0]//P:4d} "
            f"up={'/'.join(c.upgrades):24s} save={saving} "
            f"line[{c._line_nb}]={line!r} defer={toks} "
            f"ratios={ratios}"
        )
        print(f"        counts={counts(c, MAKERS)} wt={worker_targets(c)}")
