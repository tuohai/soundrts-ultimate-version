"""AoE2 jl3: worker speed sanity + wood cycle per worker."""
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
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 12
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
    p for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]

mode = collections.Counter()
delivered = collections.Counter()

from soundrts.worldorders.gathering import GatherOrder  # noqa: E402

_orig_store_cargo = GatherOrder._store_cargo


def _store_cargo(self):
    try:
        cargo = self.unit.cargo
        if cargo:
            p = getattr(self.unit, "player", None)
            if p in comps:
                delivered[(p.id, self.unit.id, cargo[0])] += int(cargo[1] or 0) / 1000.0
    except Exception:
        pass
    return _orig_store_cargo(self)


GatherOrder._store_cargo = _store_cargo

speeds = set()
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    for c in comps:
        for w in getattr(c, "_workers", ()) or ():
            speeds.add((getattr(w, "speed", None), getattr(w, "actual_speed", None)))
            o = (getattr(w, "orders", None) or ())
            o = o[0] if o else None
            kw = getattr(o, "keyword", None) or "none"
            tgt = getattr(o, "target", None)
            tn = getattr(tgt, "type_name", None) or "-"
            mode[(c.id, w.id, tn, kw, getattr(o, "mode", None))] += 1

sw = world.square_width
print(f"VIRTUAL_TIME_INTERVAL={VIRTUAL_TIME_INTERVAL} ms   square_width={sw}")
print(f"worker (speed, actual_speed) samples: {sorted(speeds, key=str)[:6]}")
print("  -> squares/sec = actual_speed / square_width")
for sp, asp in sorted(speeds, key=str)[:6]:
    if asp:
        print(f"     speed={sp} actual={asp}  {asp/sw:.4f} squares/s "
              f"-> {asp/sq if (sq:=sw) else 0:.0f} units/s")
print()
for c in comps:
    pid = c.id
    print(f"=== player {pid} {getattr(c,'faction','?')}")
    for wid in sorted({w for (p, w, *_rest) in mode if p == pid}):
        for tn in ("wood", "farm"):
            gg = sum(k for (p, w2, t, kw, m), k in mode.items()
                     if p == pid and w2 == wid and t == tn and kw == "gather")
            if not gg:
                continue
            ga = sum(k for (p, w2, t, kw, m), k in mode.items()
                     if p == pid and w2 == wid and t == tn and kw == "gather" and m == "gather")
            go = sum(k for (p, w2, t, kw, m), k in mode.items()
                     if p == pid and w2 == wid and t == tn and kw == "gather" and m == "go_gather")
            bb = sum(k for (p, w2, t, kw, m), k in mode.items()
                     if p == pid and w2 == wid and t == tn and kw == "gather" and m == "bring_back")
            d = delivered.get((pid, wid, "resource2" if tn == "wood" else "resource3"), 0.0)
            print(f"   w{wid} {tn:5}: total={gg:5d} gather={ga:5d} go={go:5d} back={bb:5d} "
                  f"delivered={d:6.0f}")
