"""AoE2 jl3: dump the AI worker list at gather re-issue time."""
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

from soundrts.worldunit.worldcreature import Creature  # noqa: E402

_orig = Creature.take_order
shown = [0]


def take_order(self, order, *a, **kw):
    try:
        pl = getattr(self, "player", None)
        if pl in comps and order and order[0] == "gather":
            old = None
            for o in (getattr(self, "orders", None) or ()):
                if getattr(o, "keyword", None) == "gather":
                    old = o
                    break
            if old is not None and shown[0] < 3:
                shown[0] += 1
                print(f"--- re-issue t={world.time//1000} player={pl.id} ---")
                print(f"    self={self.id} type={getattr(self,'type_name',None)} "
                      f"in_workers={self in (getattr(pl,'_workers',()) or ())}")
                print(f"    old target idx={pl._target_resource_index(getattr(old,'target',None))} "
                      f"mode={getattr(old,'mode',None)}")
                print(f"    new target idx={pl._target_resource_index(pl.get_object_by_id(order[1]))}")
                for u in getattr(pl, "_workers", ()) or ():
                    oo = getattr(u, "orders", None) or ()
                    kw = getattr(oo[0], "keyword", None) if oo else None
                    tg = getattr(oo[0], "target", None) if oo else None
                    print(
                        f"      w{u.id} kw={kw} tgt={getattr(tg,'type_name',None)} "
                        f"idx={pl._target_resource_index(tg)} "
                        f"mode={getattr(oo[0],'mode',None) if oo else None} "
                        f"cargo={getattr(u,'cargo',None)}"
                    )
    except Exception as e:
        print("ERR", repr(e))
    return _orig(self, order, *a, **kw)


Creature.take_order = take_order

for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
