#!/usr/bin/env python3
"""Probe a live aoe2 farm instance's class/instance attributes."""
import os
import sys
import warnings
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.argv = [sys.argv[0]]
warnings.simplefilter("ignore")
os.chdir(Path(__file__).resolve().parent)

from soundrts import config

config.debug_mode = 0
config.mods = "aoe2"
from soundrts.lib.resource import res

res.set_mods("aoe2")
res.load_rules_and_ai()
from soundrts.definitions import rules
from soundrts.lib.nofloat import PRECISION
from soundrts.world import World
from soundrts.worldclient import DirectClient, DummyClient


class _StubInterface:
    def queue_srv_event(self, *a, **k):
        pass

    def __getattr__(self, name):
        return lambda *a, **k: None


MAP = Path("mods/aoe2/multi/jl3.txt")
world = World(
    [
        ("players", ["no_enemy_player_left"], ["victory"]),
        ("players", ["no_building_left"], ["defeat"]),
        ("computers", ["no_unit_left"], ["defeat"]),
    ],
    42,
)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * PRECISION)
world._build_map()
human = DirectClient("idle_human", None)
human.faction = "britons"
human.alliance = "1"
human.interface = _StubInterface()
c = DummyClient("intermediate")
c.faction = "franks"
c.alliance = "2"
world.populate_map([human, c], random_starts=False, equivalents=True)

from soundrts.worldplayercomputer import Computer

comp = [p for p in world.players if isinstance(p, Computer)][0]
farm_cls = rules.unit_class("farm")
print("class farm:", farm_cls)
print("  cls.resource_volume_max =", getattr(farm_cls, "resource_volume_max", "NA"))
print("  cls.resource_volume_start =", getattr(farm_cls, "resource_volume_start", "NA"))

# force-build a farm
import soundrts.worldplayercomputer as wpc

made = []
orig = comp.build_or_train_or_upgradeto_or_summon


def patched(self, t, *a, **k):
    made.append(t)
    return orig(self, t, *a, **k)


comp.build_or_train_or_upgradeto_or_summon = patched

while world.time < 200000:
    world.update()

for u in list(comp.units):
    if getattr(u, "type_name", "") == "farm":
        print("instance:", type(u), u.type_name)
        print("  mro:", [k.__name__ for k in type(u).__mro__])
        print("  inst dict volume_max:", u.__dict__.get("resource_volume_max"))
        print("  inst dict volume_start:", u.__dict__.get("resource_volume_start"))
        print("  inst dict resource_qty:", u.__dict__.get("resource_qty"))
        print("  attr volume_max:", getattr(u, "resource_volume_max", "NA"))
        print("  attr volume_start:", getattr(u, "resource_volume_start", "NA"))
        print("  attr resource_qty:", getattr(u, "resource_qty", "NA"))
        print("  cls of instance is rules farm?", type(u) is farm_cls)
        break
else:
    print("no farm built; built list:", made[:20])
