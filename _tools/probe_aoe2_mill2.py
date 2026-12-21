"""AoE2 jl3: trace the mill build attempt (why does nb_mill stay 0?)."""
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
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 5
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

_orig = Computer.build_or_train_or_upgradeto_or_summon
_cnt = {}


def patched(self, t, nb=1):
    name = t.__name__ if hasattr(t, "__name__") else str(t)
    if self in comps and name in ("mill", "farm"):
        n = _cnt.get((id(self), name), 0) + 1
        _cnt[(id(self), name)] = n
        if n <= 3 or n % 100 == 0:
            req = getattr(t, "requirements", ())
            print(f"    [BUILD {name} {getattr(self,'faction','?')} n={n} "
                  f"req={req} res={[round(x/1000) for x in getattr(self,'resources',())][:3]} "
                  f"nb_mill={self.nb('mill')} fut_mill={self.future_nb(['mill'])}]")
    return _orig(self, t, nb)


Computer.build_or_train_or_upgradeto_or_summon = patched

# also trace the "order" call
_orig_order = Computer.order


def patched_order(self, nb, maker, args, **kw):
    if self in comps and args and args[0] == "build":
        print(f"      -> ORDER build {args[1:]} maker={maker} "
              f"res={[round(x/1000) for x in getattr(self,'resources',())][:3]}")
    return _orig_order(self, nb, maker, args, **kw)


Computer.order = patched_order

last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 120000:
        continue
    last[0] = t
    print(f"===== t={t // 1000}s =====")
    for c in comps:
        print(f"  {getattr(c, 'faction', '?'):>9} res={[round(x / 1000) for x in getattr(c, 'resources', ())][:3]} "
              f"nb_mill={c.nb('mill')} fut_mill={c.future_nb(['mill'])} "
              f"nb_tc={c.nb('town_center')}")
