"""AoE2 jl3: trace farm provider (mill) build."""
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

_orig = Computer._ensure_farm_provider_building
_cnt = {}


def patched(self, bt):
    name = getattr(bt, "type_name", None)
    if self in comps and name == "farm":
        n = _cnt.get(id(self), 0) + 1
        _cnt[id(self)] = n
        if n <= 4 or n % 60 == 0:
            buildables = self._worker_buildable_type_names()
            mills = [m for m in buildables if "mill" in m]
            print(f"    [PROV {getattr(self,'faction','?')} n={n} "
                  f"res={[round(x/1000) for x in getattr(self,'resources',())][:3]} "
                  f"mill_buildables={mills} "
                  f"nb_mill={self.nb('mill')} nb_frank_mill={self.nb('frank_mill')} "
                  f"fut_mill={self.future_nb(['mill'])}]")
    return _orig(self, bt)


Computer._ensure_farm_provider_building = patched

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
        print(f"  {getattr(c, 'faction', '?'):>9} res={[round(x / 1000) for x in getattr(c, 'resources', ())][:3]} "
              f"n_farms={len(farms)} nb_mill={c.nb('mill')} nb_frankmill={c.nb('frank_mill')} "
              f"nb_barracks={c.nb('frank_barracks')}")
