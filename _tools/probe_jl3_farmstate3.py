"""AoE2 jl3: farm state (qty) + gross food income + spend."""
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

MAP = ROOT / "mods" / "aoe2" / "multi" / "jl3.txt"
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 12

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
    p
    for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
][0]

print("militia cost", getattr(rules.unit_class("militia"), "cost", None))
print("frank_barracks cost", getattr(rules.unit_class("frank_barracks"), "cost", None))
print("frank_mill cost", getattr(rules.unit_class("frank_mill"), "cost", None))

last = [0]
prev = [None]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 30000:
        continue
    last[0] = t
    r = comp.resources
    farms = [u for u in comp.units if getattr(u, "type_name", "") == "farm"]
    fq = [getattr(u, "resource_qty", 0) for u in farms]
    mil = sum(1 for u in comp.units if getattr(u, "type_name", "") == "militia")
    farmers = 0
    for w in comp._workers:
        for o in (getattr(w, "orders", None) or ()):
            if getattr(o, "keyword", None) == "gather":
                tg = getattr(o, "target", None)
                if getattr(tg, "type_name", "") in ("farm", "orchard"):
                    farmers += 1
                break
    line = (
        f"t={t//1000:5d}s food={r[2]/1000:7.1f} wood={r[1]/1000:6.1f} "
        f"gold={r[0]/1000:6.1f} farms={len(farms)} fq={fq} farmers={farmers} mil={mil}"
    )
    if prev[0] is not None:
        line += f"  dfood={(r[2]-prev[0][0])/1000:+.1f} dwood={(r[1]-prev[0][1])/1000:+.1f}"
    prev[0] = (r[2], r[1])
    print(line)
