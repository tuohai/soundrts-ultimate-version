"""AoE2 jl3: why do villagers die in the first minutes?"""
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
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 12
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

# Instrument damage sources.
from soundrts.worldunit.worldcreature import Creature  # noqa: E402

_dmg = {}
_orig_take_damage = getattr(Creature, "take_damage", None)


def take_damage(self, amount, *a, **k):
    try:
        owner = getattr(self, "player", None)
        if owner in comps:
            key = (getattr(self, "type_name", "?"), getattr(owner, "faction", "?"))
            _dmg[key] = _dmg.get(key, 0) + 1
    except Exception:
        pass
    if _orig_take_damage is None:
        return None
    return _orig_take_damage(self, amount, *a, **k)


if _orig_take_damage is not None:
    Creature.take_damage = take_damage

# What are the attacking orders on workers?
_attacks = {}
_orig_take_order = Creature.take_order


def take_order(self, order, *a, **k):
    try:
        if order and str(order[0]) == "attack":
            owner = getattr(self, "player", None)
            if owner in comps:
                tn = getattr(self, "type_name", "?")
                tgt = None
                if len(order) > 1:
                    tgt = order[1]
                key = (tn, str(tgt)[:40])
                _attacks[key] = _attacks.get(key, 0) + 1
    except Exception:
        pass
    return _orig_take_order(self, order, *a, **k)


Creature.take_order = take_order

print(f"map={MAPNAME} seed={SEED} minutes={MINUTES}")
last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 60000:
        continue
    last[0] = t
    for c in comps:
        vil = 0
        for u in getattr(c, "units", ()) or ():
            if getattr(u, "is_a_building", False):
                continue
            tn = getattr(u, "type_name", "?")
            if "villager" in tn or tn == "peasant" or tn == "herdsman":
                vil += 1
        r = [round(x / 1000) for x in getattr(c, "resources", ())]
        print(f"  t={t // 1000}s {c.faction:>8} vil={vil} res={r} line={c._line_nb}")

print()
print("--- damage events on comp units ---")
for k, v in sorted(_dmg.items(), key=lambda kv: -kv[1])[:25]:
    print(f"  {v:4d}  {k}")
print()
print("--- attack orders issued by comp units ---")
for k, v in sorted(_attacks.items(), key=lambda kv: -kv[1])[:25]:
    print(f"  {v:4d}  {k}")
