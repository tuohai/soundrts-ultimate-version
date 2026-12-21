"""AoE2 jl3: per-farmer continuous gather detail (mode, cargo, distance)."""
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

last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 20000:
        continue
    last[0] = t
    farms = [u for u in comp.units if getattr(u, "type_name", "") == "farm"]
    fq = [(f.place.id, getattr(f, "resource_qty", 0)) for f in farms]
    print(f"--- t={t//1000}s food_bank={comp.resources[2]/1000:.1f} farms={fq}")
    for w in comp._workers:
        o = (getattr(w, "orders", None) or ())
        if not o:
            print(f"    w{id(w) % 10000} IDLE")
            continue
        go = o[0]
        kw = getattr(go, "keyword", None)
        tg = getattr(go, "target", None)
        mode = getattr(go, "mode", None)
        cargo = getattr(w, "cargo", None)
        accum = getattr(go, "_cont_accum", None)
        last_t = getattr(go, "_cont_last_t", None)
        extra = ""
        if tg is not None and getattr(tg, "place", None) is not None:
            d = int(((w.x - tg.place.x) ** 2 + (w.y - tg.place.y) ** 2) ** 0.5)
            extra = f" d={d}"
        print(
            f"    w{id(w) % 10000} {kw}/{mode} tgt={getattr(tg,'type_name',None)}"
            f"{extra} cargo={cargo} accum={accum} last_t={last_t}"
        )
