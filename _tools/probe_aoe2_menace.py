"""AoE2 jl3: measure the attack-gate numbers.

For each AI: own army menace, enemy menace at the target place, and the
"need" the dispatcher computes (enemy_menace * attack_ratio / 100).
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
human_player = world.players[0]
print(f"human player id={human_player.id} faction={human_player.faction}")

last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    if world.time - last[0] < 60000:
        continue
    last[0] = world.time
    print(f"--- t={world.time // 1000}s ---")
    hu = [
        (getattr(u, "type_name", "?"), getattr(u, "menace", 0))
        for u in getattr(human_player, "units", ()) or ()
        if not getattr(u, "is_a_building", False)
    ]
    print(f"  HUMAN units={hu}")
    for ci, c in enumerate(comps):
        own = [
            (getattr(u, "type_name", "?"), getattr(u, "menace", 0))
            for u in getattr(c, "units", ()) or ()
            if not getattr(u, "is_a_building", False)
            and not (getattr(u, "type_name", "") or "").endswith("villager")
            and (getattr(u, "type_name", "") or "") not in ("peasant", "herdsman")
        ]
        own_men = sum(m for _, m in own)
        ep = list(getattr(c, "_enemy_presence", ()))
        em = [(getattr(p, "type_name", "?"), c.enemy_menace(p)) for p in ep]
        best = max((m for _, m in em), default=0)
        ratio = getattr(c, "_attack_ratio", 0)
        need = best * ratio // 100
        print(
            f"    AI{ci} {c.faction}: army={own} own_menace={own_men} "
            f"ep_menace={em} need={need} "
            f"{'PASS' if own_men > need else 'BLOCKED'} "
            f"line={c._line_nb} idle_fighters={len(c._idle_fighters)}"
        )
