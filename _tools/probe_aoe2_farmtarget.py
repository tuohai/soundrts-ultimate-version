"""AoE2 jl3: debug which build target a farm gets and why."""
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
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 6
SEED = int(sys.argv[3]) if len(sys.argv) > 3 else 42
WHICH = int(sys.argv[4]) if len(sys.argv) > 4 else 0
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
target = comps[WHICH]

import soundrts.worldplayercomputer_sc_build as scb

_orig_cbt = scb.choose_build_target


def patched_cbt(ai, building_type, starting_place=None, resource_type=None):
    r = _orig_cbt(ai, building_type, starting_place=starting_place,
                  resource_type=resource_type)
    if ai is target and getattr(building_type, "__name__", "") == "farm":
        print(f"t={world.time // 1000:>4}s choose_build_target(farm) "
              f"start={getattr(starting_place, 'name', None)} "
              f"rtype={resource_type} -> {getattr(r, 'place', None) and r.place.name} "
              f"res_type={getattr(r, 'type_name', None)}")
    return r


scb.choose_build_target = patched_cbt
import soundrts.worldplayercomputer as wpc

wpc.choose_build_target = patched_cbt

for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()

print("farms:", [getattr(u.place, "name", "?")
                 for u in target.units if getattr(u, "type_name", "") == "farm"])
print("sites:", [getattr(u.place, "name", "?")
                 for u in target.units
                 if getattr(u, "is_a_building", False)
                 and not getattr(u, "hp_max", 0)])
