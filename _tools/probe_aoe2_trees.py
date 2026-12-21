"""AoE2 jl3: can the AI actually find wood (trees) near its base?"""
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
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 6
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
target = comps[-1]

from soundrts.worldunit.worldcreature import Creature

_orig_send = Computer._send_workers_toward_resources
_log = []


def send(self, resource_indices, max_workers=None):
    if self is target:
        _log.append((world.time, tuple(resource_indices)))
    return _orig_send(self, resource_indices, max_workers)


Computer._send_workers_toward_resources = send

last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 60000:
        continue
    last[0] = t
    print(f"--- t={t//1000}s res={[round(x/1000) for x in target.resources]}")
    # known deposits
    for rtype in ("resource1", "resource2"):
        cands = []
        for u in getattr(target, "units", ()) or ():
            pass
        # look at world objects the AI perceives
        try:
            known = list(target.known_deposits() or ())
        except Exception as e:
            known = []
            print("   known_deposits err:", e)
        counts = {}
        for d in known:
            tn = getattr(d, "type_name", "?")
            counts[tn] = counts.get(tn, 0) + 1
        print(f"   known_deposits({rtype}) counts={counts}")
    # try choosing a wood target from a worker
    for u in getattr(target, "units", ()) or ():
        tn = getattr(u, "type_name", "?")
        if "villager" not in tn and tn != "peasant":
            continue
        try:
            wt = target._choose_gather_target(u, resource_indices=[1])
        except Exception as e:
            wt = f"ERR {e}"
        try:
            ft = target._choose_gather_target(u, resource_indices=[2])
        except Exception as e:
            ft = f"ERR {e}"
        print(f"   worker wood_target={getattr(wt,'type_name',wt)} food_target={getattr(ft,'type_name',ft)}")
        break

print()
print("=== send calls (sampled) ===")
for e in _log[:: max(1, len(_log) // 30)]:
    print(f"t={e[0]//1000}s req={e[1]}")
