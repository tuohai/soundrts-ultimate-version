"""AoE2 jl3: trace _build_anchor_place + farm placement target."""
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

MAP = ROOT / "mods" / "aoe2" / "multi" / "jl3.txt"
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 3

world = World([], 42)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * 1000)
world._build_map()


class _StubInterface:
    def queue_srv_event(self, *a, **k):
        pass

    def __getattr__(self, name):
        return lambda *a, **k: None


human = DirectClient("idle_human", None)
human.faction = "britons"
human.alliance = "1"
human.interface = _StubInterface()
clients = [human]
for faction, alliance in [("franks", "2")]:
    c = DummyClient("intermediate")
    c.faction = faction
    c.alliance = alliance
    clients.append(c)
world.populate_map(clients, random_starts=False, equivalents=True)

comp = [
    p
    for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
][0]

orig_anchor = Computer._build_anchor_place
orig_build = Computer.build_or_train_or_upgradeto_or_summon


def anchor(self, building_type):
    out = orig_anchor(self, building_type)
    name = getattr(building_type, "type_name", None)
    if name in ("farm", "mill", "frank_mill"):
        units = [
            (getattr(u, "type_name", ""), getattr(getattr(u, "place", None), "x", None),
             getattr(getattr(u, "place", None), "y", None))
            for u in getattr(self, "units", ()) or ()
        ]
        print(
            f"  anchor({name}) -> ({getattr(out,'x',None)},{getattr(out,'y',None)}) "
            f"t={self.world.time//1000}s units={units}"
        )
    return out


def build(self, t, nb=1):
    name = getattr(t, "type_name", None)
    if name in ("farm", "mill", "frank_mill"):
        print(f"  build({name}) t={self.world.time//1000}s")
    return orig_build(self, t, nb)


Computer._build_anchor_place = anchor
Computer.build_or_train_or_upgradeto_or_summon = build

for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()

print()
print("final units:")
for u in getattr(comp, "units", ()) or ():
    p = getattr(u, "place", None)
    print(
        f"   {getattr(u,'type_name','')} at "
        f"({getattr(p,'x',None)},{getattr(p,'y',None)})"
    )
