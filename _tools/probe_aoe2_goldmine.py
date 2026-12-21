"""AoE2 jl3: which resource deposits do the intermediate AIs actually gather?

Line 8 of the intermediate plan is e.g. ``get 4 militia 8 aoe_archer``
= 4*20 + 8*45 = 440 gold.  This probe records every gather target chosen by
the AI, keyed by the deposit's ``resource_type``.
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
comp_ids = {id(c) for c in comps}

tgt = collections.defaultdict(collections.Counter)
_orig = Computer._choose_gather_target_compute


def choose(self, worker, origin, resource_indices=None):
    r = _orig(self, worker, origin, resource_indices)
    if id(self) in comp_ids and r is not None:
        rt = getattr(r, "resource_type", None)
        tn = getattr(r, "type_name", None)
        tgt[id(self)][f"{rt}/{tn}"] += 1
    return r


Computer._choose_gather_target_compute = choose

print("--- gather targets per AI ---")
last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 300000:
        continue
    last[0] = t
    for c in comps:
        r = [round(x / 1000) for x in getattr(c, "resources", ())]
        ups = set(getattr(c, "upgrades", None) or ())
        blds = sorted(
            getattr(u, "type_name", "?")
            for u in getattr(c, "units", ()) or ()
            if getattr(u, "is_a_building", False)
        )
        print(
            f"  t={t // 1000:4d} {c.faction:>8} "
            f"{'F' if 'feudal_age' in ups else 'D'} line={c._line_nb} res={r}"
        )
        print(f"         targets={dict(tgt[id(c)])}")
        print(f"         buildings={blds}")

print()
print("=== totals per AI ===")
for c in comps:
    print(f"  {c.faction:>8} ai={c.id}: {dict(tgt[id(c)])}")
