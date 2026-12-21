"""AoE2 jl3: log what the AI tries to build and why it gives up."""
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
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 20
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

INTEREST = (
    "mining_camp",
    "lumbermill",
    "mill",
    "archery_range",
    "barracks",
    "frank_barracks",
    "briton_barracks",
    "stables",
    "frank_stable",
    "briton_stable",
    "militia",
    "aoe_archer",
    "scout_cavalry",
)


def watch(c):
    orig = c.build_or_train_or_upgradeto_or_summon

    def patched(t, nb=1):
        tn = t if isinstance(t, str) else getattr(t, "__name__", "?")
        if tn in INTEREST:
            res = getattr(c, "resources", None) or ()
            uc = rules.unit_class(tn)
            cost = getattr(uc, "cost", None) or () if uc is not None else ()
            r = orig(t, nb)
            print(
                f"  t={c.world.time:>8} {getattr(c,'faction','?'):>8} "
                f"BUILD({tn}, nb={nb}) -> {r} cost={cost} "
                f"res={[int(x) for x in res]} line={getattr(c,'_line_nb','?')} "
                f"upg={','.join(getattr(c,'upgrades',()) or ())}"
            )
            return r
        return orig(t, nb)

    c.build_or_train_or_upgradeto_or_summon = patched


for c in comps:
    watch(c)

ticks = int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)
for _ in range(ticks):
    world.update()

print("\n=== FINAL ===")
for c in comps:
    blds = sorted(
        getattr(u, "type_name", "?")
        for u in c.units
        if getattr(u, "is_a_building", False)
    )
    print(
        f"{getattr(c,'faction','?'):>8}: upg={list(getattr(c,'upgrades',()))} "
        f"line={getattr(c,'_line_nb','?')} res={[int(x) for x in c.resources]} bld={blds}"
    )
