"""AoE2 jl3: measure the attack gate (menace vs ratio) for each AI."""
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
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 25
SEED = int(sys.argv[3]) if len(sys.argv) > 3 else 42
MAP = ROOT / "mods" / "aoe2" / "multi" / MAPNAME

from soundrts.lib.nofloat import PRECISION as P

world = World([], SEED)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * P)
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
players = list(world.players)
hp = players[0]
comps = [
    p
    for p in players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]

from soundrts.worldunit import Soldier

human_base_places = [
    u.place for u in hp.units if getattr(u, "is_a_building", False)
]
print("human base buildings:", [(u.type_name, u.place.id) for u in hp.units if getattr(u, "is_a_building", False)])
print("human units:", [(u.type_name, getattr(u, "is_vulnerable", None)) for u in hp.units])

last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 120000:
        continue
    last[0] = t
    print(f"--- t={t} ---")
    for c in comps:
        fighters = list(c._idle_fighters)
        menace = sum(u.menace for u in fighters if u.speed > 0)
        ep = list(getattr(c, "_enemy_presence", ()) or ())
        em = c._enemy_menace or {}
        top = sorted(em.items(), key=lambda kv: -kv[1])[:4]
        ratio = c._attack_ratio
        print(
            f"  {getattr(c,'faction','?'):>8} fighters={len(fighters)} menace={menace} "
            f"ratio={ratio} need>{max([v for _, v in top] or [0]) * ratio // 100} "
            f"enemy_places={[(p.id, em.get(p)) for p in ep[:4]]} "
            f"top_menace={[(p.id, v) for p, v in top]}"
        )
        if fighters and ep:
            p0 = ep[0]
            print(
                f"      should_attack(place {p0.id}) = {c._units_should_attack(fighters, p0)} "
                f"powerful_enough={c._is_powerful_enough(fighters, p0)} "
                f"enemy_menace={c.enemy_menace(p0)}"
            )
