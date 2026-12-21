"""AoE2 jl3: count gather orders per resource index for each intermediate AI.

militia (20 gold) + aoe_archer (45 gold) need 440 gold on line 8.
This probe shows which resources the AI actually sends workers to.
"""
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

# Count how many workers are actually gathering each resource index right now.
print("--- workers per resource index (sampled) ---")
last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 180000:
        continue
    last[0] = t
    for c in comps:
        counts = collections.Counter()
        for u in getattr(c, "units", ()) or ():
            if not getattr(u, "is_a_worker", False) and not getattr(
                u, "can_gather_deposit", None
            ):
                continue
            o = getattr(u, "orders", None) or []
            if not o:
                continue
            kw = o[0].keyword
            if kw not in ("gather", "auto_explore"):
                continue
            if kw == "auto_explore":
                counts["explore"] += 1
                continue
            counts["gather"] += 1
        # Which resource are they on?
        per = collections.Counter()
        for u in getattr(c, "units", ()) or ():
            if not getattr(u, "can_gather_deposit", None):
                continue
            o = getattr(u, "orders", None) or []
            if not o or o[0].keyword != "gather":
                continue
            tgt = getattr(u, "gather_target", None)
            if tgt is None:
                per["?"] += 1
                continue
            per[c._target_resource_index(tgt)] += 1
        r = [round(x / 1000) for x in getattr(c, "resources", ())]
        ups = set(getattr(c, "upgrades", None) or ())
        print(
            f"  t={t // 1000:4d} {c.faction:>8} "
            f"{'F' if 'feudal_age' in ups else 'D'} line={c._line_nb} res={r} "
            f"gather_by_res={dict(per)}"
        )
