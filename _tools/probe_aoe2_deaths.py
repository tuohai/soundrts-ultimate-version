"""AoE2 jl3: who kills the AI's villagers, and when."""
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
comp_ids = {id(c) for c in comps}

# Track every attack the AI orders on a neutral wild animal, and every villager death.
from soundrts.worldunit.worldcreature import Creature

_orig_take = Creature.take_order
attacks = []


def take_order(self, order, *a, **k):
    try:
        if order and str(order[0]) == "attack":
            owner = getattr(self, "player", None)
            if id(owner) in comp_ids:
                tgt = self.player.get_object_by_id(order[1])
                tn = getattr(tgt, "type_name", "?")
                if tn not in ("boar", "deer", "sheep", "wolf", "cow"):
                    pass
                else:
                    attacks.append(
                        (
                            world.time,
                            comps.index(owner),
                            getattr(self, "type_name", "?"),
                            tn,
                            getattr(tgt, "hp", None),
                            bool(getattr(self, "_lure_animal", None) is not None),
                        )
                    )
    except Exception:
        pass
    return _orig_take(self, order, *a, **k)


Creature.take_order = take_order

deaths = []
_orig_die = None


def _patch_death(unit, attacker=None):
    deaths.append(
        (
            world.time,
            getattr(getattr(unit, "player", None), "id", None),
            getattr(unit, "type_name", "?"),
            getattr(attacker, "type_name", None),
            getattr(getattr(attacker, "player", None), "id", None),
        )
    )


# find the death hook
import soundrts.worldunit.worldcreature as WC

_orig_die = WC.Creature.die


def die(self, attacker=None, *a, **k):
    r = _orig_die(self, attacker, *a, **k)
    try:
        _patch_death(self, attacker)
    except Exception:
        pass
    return r


WC.Creature.die = die

# also count villagers that *die* via the hp<=0 path above (Creature.die is
# called there, so the hook above already sees them)

for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()

print(f"=== {MAPNAME} {MINUTES}min ===")
print(f"AI attacks on wild animals: {len(attacks)}")
byk = collections.Counter((a[1], a[3]) for a in attacks)
print("   by (AI, animal):", dict(byk))
lure = collections.Counter((a[1], a[3]) for a in attacks if a[5])
print("   by (AI, animal) for LURE workers only:", dict(lure))
print()
print("AI unit deaths:")
for d in deaths:
    pid = d[1]
    label = "?"
    for c in comps:
        if c.id == pid:
            label = f"AI{comps.index(c)}"
    if label != "?":
        print(f"   t={d[0] // 1000:>4}s {label} lost {d[2]} (killed by {d[3]})")
