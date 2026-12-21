"""AoE2 jl3: trace buildingsite progress in detail."""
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
    from soundrts.worldunit.worldcreature import BuildingSite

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

last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 30000:
        continue
    last[0] = t
    sites = [u for u in comp.units if isinstance(u, BuildingSite)]
    if not sites:
        continue
    print(f"== t={t//1000}s res={[round(x/1000) for x in comp.resources[:3]]}")
    for s in sites:
        attrs = {}
        for a in (
            "hp", "hp_max", "resource_qty", "built_resource_qty",
            "construction_progress", "self_construct", "is_built",
        ):
            if hasattr(s, a):
                attrs[a] = getattr(s, a)
        print(f"    site id={s.id} place={s.place} {attrs}")
        # builders
        for w in comp._workers:
            for o in (getattr(w, "orders", None) or ()):
                if getattr(o, "keyword", None) in ("build", "repair"):
                    tgt = getattr(o, "target", None)
                    print(
                        f"      builder w@{w.place} {o.keyword} tgt={getattr(tgt,'type_name',None)}"
                        f"@{getattr(tgt,'place',None)} cargo={getattr(w,'cargo',None)}"
                    )
