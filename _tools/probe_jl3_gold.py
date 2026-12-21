"""jl3: gold availability + plan gold needs + gather dispatch state."""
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
    from soundrts.worldresource import Deposit
sys.argv = saved

config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()

MAP = ROOT / "mods" / "aoe2" / "multi" / "jl3.txt"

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

# All deposits in the world, grouped by resource type
deposits = {}
for o in world.objects:
    if isinstance(o, Deposit):
        deposits.setdefault(o.resource_type, []).append(o)
print("deposits in world:")
for k, v in sorted(deposits.items()):
    print(f"  {k}: {len(v)}")

for c in comps:
    base = c._builders_place()
    print(f"\n{c.faction}: base={base.place if base else None}")
    seen = {}
    for o in list(c.perception) + list(c.memory):
        if isinstance(o, Deposit):
            seen[o.resource_type] = seen.get(o.resource_type, 0) + 1
    print(f"  known deposits: {seen}")
    print(f"  plan line: {c._plan[c._line_nb]!r}")
    print(f"  nb_workers_to_get={c.nb_workers_to_get}")
    # gold cost of the get-line units
    for line in c._plan:
        if isinstance(line, str) and line.startswith("get "):
            parts = line.split()[1:]
            n = 1
            costs = []
            for tok in parts:
                if tok.isdigit():
                    n = int(tok)
                    continue
                name = c.equivalent(tok)
                uc = rules.unit_class(name)
                cost = getattr(uc, "cost", None) or () if uc else ()
                costs.append((tok, n, cost))
                n = 1
            print(f"  {line!r} -> {costs}")
