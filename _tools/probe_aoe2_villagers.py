"""AoE2 jl3: (a) who kills AI villagers, (b) when does the AI launch a REAL
military attack (not a villager hunting sheep).

(a) samples every AI villager's hp each tick; when it drops, record the
    ``last_attacker`` type.
(b) counts "attack" orders issued by MILITARY units only, and records which
    plan line the AI was on.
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
comp_index = {id(c): i for i, c in enumerate(comps)}


def _is_villager(tn):
    return bool(tn) and (
        tn == "peasant" or "villager" in tn or tn == "herdsman" or "herdswoman" in tn
    )


def _is_military(tn):
    if not tn or _is_villager(tn):
        return False
    return tn not in ("sheep", "boar", "deer", "wolf", "cow", "scout_cavalry")


# ---- (b) military attacks ----
from soundrts.worldunit.worldcreature import Creature

_orig_take = Creature.take_order
mil_attacks = collections.defaultdict(list)


def take_order(self, order, *a, **k):
    try:
        if order and str(order[0]) == "attack":
            ci = comp_index.get(id(getattr(self, "player", None)))
            if ci is not None:
                tn = getattr(self, "type_name", "?")
                if _is_military(tn):
                    tgt = None
                    try:
                        tgt = self.player.get_object_by_id(order[1])
                    except Exception:
                        pass
                    mil_attacks[ci].append(
                        (
                            world.time,
                            tn,
                            getattr(tgt, "type_name", "?"),
                            bool(getattr(tgt, "player", None) is not None
                                 and not getattr(tgt.player, "neutral", False)),
                            getattr(self, "_line_nb", None),
                        )
                    )
    except Exception:
        pass
    return _orig_take(self, order, *a, **k)


Creature.take_order = take_order

# ---- (a) villager hp watch ----
prev_hp = {}
vil_deaths = []
hurt = collections.Counter()

for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    for ci, c in enumerate(comps):
        for u in getattr(c, "units", ()) or ():
            tn = getattr(u, "type_name", "") or ""
            if not _is_villager(tn):
                continue
            hp = getattr(u, "hp", 0)
            key = id(u)
            if key in prev_hp and hp < prev_hp[key]:
                la = getattr(u, "last_attacker", None)
                hurt[(ci, getattr(la, "type_name", None))] += 1
            prev_hp[key] = hp
        # count current villagers
    for ci, c in enumerate(comps):
        live = sum(
            1
            for u in getattr(c, "units", ()) or ()
            if _is_villager(getattr(u, "type_name", "") or "")
            and getattr(u, "hp", 0) > 0
        )
        vil_deaths.append((world.time, ci, live))

print(f"=== {MAPNAME} seed={SEED} {MINUTES}min ===")
print("(a) villager HP drops, by (AI, attacker type):")
for (ci, atk), n in hurt.most_common(20):
    print(f"    AI{ci} hurt by {atk}: {n} events")

print()
print("(a) villager count over time:")
times = sorted({t for t, _, _ in vil_deaths})
for ci in range(len(comps)):
    series = [(t, l) for t, c2, l in vil_deaths if c2 == ci]
    pts = [(t // 1000, l) for t, l in series if t % 60000 == 0]
    print(f"    AI{ci}: {pts}")

print()
print("(b) MILITARY attack orders:")
for ci in sorted(mil_attacks):
    lst = mil_attacks[ci]
    print(f"    AI{ci}: {len(lst)} military attack orders")
    for e in lst[:20]:
        print(f"        t={e[0] // 1000:>4}s {e[1]} -> {e[2]} enemy={e[3]} line={e[4]}")
