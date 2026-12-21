"""AoE2 jl3: why is the farm placed 2 squares away from the mill?

Prints, for each AI: the TC/mill square, every known meadow (square coords,
distance to the mill, and whether the meadow is still free), and what
``choose_build_target`` actually returns for a farm.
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
    from soundrts.worldplayercomputer_sc_build import (
        _meadow_candidates,
        choose_build_target,
        townhall_place,
    )
sys.argv = saved

logging.disable(logging.WARNING)
config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()

MAPNAME = sys.argv[1] if len(sys.argv) > 1 else "jl3.txt"
MINUTES = float(sys.argv[2]) if len(sys.argv) > 2 else 4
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

farm_cls = rules.unit_class("farm")
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()

sw = world.square_width
print("square_width", sw)
for ci, c in enumerate(comps):
    units = list(getattr(c, "units", ()) or ())
    mills = [
        u
        for u in units
        if getattr(u, "type_name", "") in ("mill", "frank_mill", "briton_mill")
    ]
    tc = townhall_place(c)
    mill = mills[0] if mills else None
    anchor = mill.place if mill is not None else tc
    print(f"--- AI{ci} {c.faction} tc={tc} mill={mill.place if mill else None}")
    if anchor is None:
        continue
    cands = _meadow_candidates(c, anchor, None)
    print(f"    meadow candidates from anchor ({len(cands)}):")
    for m in cands:
        p = m.place
        d = abs(p.x - anchor.x) + abs(p.y - anchor.y)
        print(
            f"       sq=({p.x // sw},{p.y // sw}) manhattan={d}"
            f" ({d / sw:.1f} squares) id={m.id}"
        )
    chosen = choose_build_target(c, farm_cls, starting_place=anchor, resource_type=None)
    if chosen is not None:
        p = chosen.place
        d = abs(p.x - anchor.x) + abs(p.y - anchor.y)
        print(f"    choose_build_target(farm) -> sq=({p.x // sw},{p.y // sw}) d={d / sw:.1f} squares")
    else:
        print("    choose_build_target(farm) -> None")
