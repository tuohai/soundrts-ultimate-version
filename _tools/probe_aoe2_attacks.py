"""AoE2 jl3: what are villagers attacking, and how many of them die?"""
from __future__ import annotations

import collections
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

MAPNAME = sys.argv[1] if len(sys.argv) > 1 else "jl3.txt"
MINUTES = float(sys.argv[2]) if len(sys.argv) > 2 else 12
SEED = int(sys.argv[3]) if len(sys.argv) > 3 else 42
MAP = ROOT / "mods" / "aoe2" / "multi" / MAPNAME


class _StubInterface:
    def queue_srv_event(self, *args, **kwargs):
        pass

    def __getattr__(self, name):
        return lambda *a, **k: None


world = World([], SEED)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * 1000)
world._build_map()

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

known = {}
attack_tally = [collections.Counter() for _ in comps]
death_tally = [collections.Counter() for _ in comps]


def vil_kind(u):
    tn = getattr(u, "type_name", "") or ""
    if "villager" in tn or tn in ("peasant", "herdsman"):
        return "vil"
    return None


for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    for ci, c in enumerate(comps):
        for u in getattr(c, "units", ()) or ():
            if vil_kind(u) is None:
                continue
            orders = getattr(u, "orders", None) or ()
            if not orders:
                continue
            o = orders[0]
            if getattr(o, "keyword", None) == "attack":
                tgt = getattr(o, "target", None)
                tn = getattr(tgt, "type_name", None) if tgt is not None else None
                attack_tally[ci][tn or "?"] += 1
        # detect deaths: villagers we saw before are gone
        cur = {id(u) for u in getattr(c, "units", ()) or () if vil_kind(u) is not None}
        for k in list(known.get(ci, ())):
            if k not in cur:
                death_tally[ci]["died"] += 1
        known[ci] = cur

for ci, c in enumerate(comps):
    print(f"--- AI{ci} {c.faction} ---")
    print(f"   villager deaths: {death_tally[ci]['died']}")
    print("   attack targets (tick samples):")
    for name, n in attack_tally[ci].most_common(10):
        print(f"      {name:<20} {n}")
