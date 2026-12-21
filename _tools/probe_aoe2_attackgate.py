"""AoE2 jl3: why don't the AIs attack?  Instrument the attack gate.

For each AI: _enemy_presence size, _idle_fighters size, the menace ratio the
attack dispatcher computes, and the number of units it sends.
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
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 15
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
comp_index = {id(c): i for i, c in enumerate(comps)}

from soundrts.worldplayercomputer import Computer as C

_orig_attack = C._eventually_attack
attack_log = []


def _patched_attack(self, places):
    ci = comp_index.get(id(self))
    if ci is None:
        return _orig_attack(self, places)
    fighters = self._idle_fighters
    ep = getattr(self, "_enemy_presence", ())
    before = {id(u) for u in self.units}
    r = _orig_attack(self, places)
    sent = [
        u
        for u in self.units
        if id(u) not in before
    ]
    # who is now attacking?
    atk = [
        (getattr(u, "type_name", "?"), getattr(u, "orders", None) and u.orders[0].keyword)
        for u in self.units
        if getattr(u, "orders", None)
        and u.orders[0].keyword == "attack"
    ]
    attack_log.append(
        (
            world.time,
            ci,
            len(places),
            len(fighters),
            len(ep),
            self._attack_ratio,
            len(atk),
            [getattr(p, "type_name", "?") for p in list(ep)[:4]],
        )
    )
    return r


C._eventually_attack = _patched_attack

for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()

print(f"=== {MAPNAME} {MINUTES}min ===")
for ci in range(len(comps)):
    rows = [a for a in attack_log if a[1] == ci]
    if not rows:
        print(f"  AI{ci}: _eventually_attack never called")
        continue
    print(f"  AI{ci}: {len(rows)} calls")
    for a in rows[:6]:
        print(f"      t={a[0] // 1000:>4}s places={a[2]} fighters={a[3]} "
              f"enemy_presence={a[4]} ratio={a[5]} atk_units={a[6]} ep={a[7]}")
    print("      ...")
    for a in rows[-4:]:
        print(f"      t={a[0] // 1000:>4}s places={a[2]} fighters={a[3]} "
              f"enemy_presence={a[4]} ratio={a[5]} atk_units={a[6]} ep={a[7]}")
    print(f"      atk_units>0 in {sum(1 for a in rows if a[6] > 0)}/{len(rows)} calls")

print()
for c in comps:
    print(f"  AI{comps.index(c)} {c.faction}: "
          f"enemy_presence={len(getattr(c, '_enemy_presence', ()))} "
          f"idle_fighters={len(c._idle_fighters)} "
          f"constant_attacks={getattr(c, 'constant_attacks', None)} "
          f"attack_ratio={getattr(c, '_attack_ratio', None)} "
          f"line={c._line_nb} "
          f"upgrades={sorted(getattr(c, 'upgrades', None) or ())}")
    units = sorted(
        (getattr(u, "type_name", "?"), getattr(u, "menace", 0),
         getattr(u, "orders", None) and u.orders[0].keyword)
        for u in getattr(c, "units", ()) or ()
        if not getattr(u, "is_a_building", False)
    )
    print(f"      units={units}")
    ep = list(getattr(c, "_enemy_presence", ()))
    print("      enemy_menace per place: "
          + str([(getattr(p, "type_name", "?"), c.enemy_menace(p)) for p in ep]))
    print("      own menace total: "
          + str(sum(getattr(u, "menace", 0)
                    for u in getattr(c, "units", ()) or ()
                    if not getattr(u, "is_a_building", False))))
