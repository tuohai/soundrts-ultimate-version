"""AoE2 jl3: log per-worker gather assignment + caps per turn."""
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

MAP = ROOT / "mods" / "aoe2" / "multi" / "jl3.txt"
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 8

world = World([], 42)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * 1000)
world._build_map()


class _StubInterface:
    def queue_srv_event(self, *a, **k):
        pass

    def __getattr__(self, name):
        return lambda *a, **k: None


human = DirectClient("idle_human", None)
human.faction = "britons"
human.alliance = "1"
human.interface = _StubInterface()
clients = [human]
for faction, alliance in [("franks", "2")]:
    c = DummyClient("intermediate")
    c.faction = faction
    c.alliance = alliance
    clients.append(c)
world.populate_map(clients, random_starts=False, equivalents=True)

comp = [
    p for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
][0]

orig = Computer._send_workers_toward_resources
CALLS = []


def patched(self, resource_indices, max_workers=None):
    CALLS.append((world.time // 1000, list(resource_indices)))
    return orig(self, resource_indices, max_workers)


Computer._send_workers_toward_resources = patched

last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] >= 30000:
        last[0] = t
        n_w = max(1, len(getattr(comp, "_workers", ()) or ()))
        caps = {
            0: 2,
            1: comp._wood_gather_worker_cap(n_w),
            2: (max(3, n_w // 2) if comp._age_up_needs_food()
                else max(4, (n_w * 2) // 3) if comp._saving_food_for_age()
                else 2),
        }
        rows = []
        for u in getattr(comp, "_workers", ()) or ():
            go = comp._worker_gather_order(u)
            if go is None:
                rows.append("idle")
            else:
                t2 = getattr(go, "target", None)
                tn = getattr(t2, "type_name", type(t2).__name__)
                idx = comp._target_resource_index(t2)
                rows.append(f"r{idx}:{tn}#{getattr(t2,'id','?')}")
        counts = {}
        for u in getattr(comp, "_workers", ()) or ():
            i = comp._worker_gather_resource_index(u)
            if i is not None:
                counts[i] = counts.get(i, 0) + 1
        print(f"=== t={t//1000}s nw={n_w} caps={caps} counts={counts} "
              f"res={list(comp.resources)} food={comp.resources[2]/1000:.1f}")
        print("    " + " | ".join(rows))
        print("    calls=" + str(CALLS[:14]))
        CALLS.clear()
