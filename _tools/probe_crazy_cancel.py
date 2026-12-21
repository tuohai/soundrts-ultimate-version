"""crazyMod z5: why does the sweep detector never reach the suspect square?

Hypothesis: the regular attack machinery (``_send_units``) cancels the
detector's "go <suspect square>" order every tick, so the detector never
arrives and the hidden base is never re-detected.
"""
from __future__ import annotations

import os
import sys
import warnings
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

saved = sys.argv
sys.argv = [saved[0] if saved else "probe"]
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    from soundrts import config
    from soundrts.definitions import VIRTUAL_TIME_INTERVAL
    from soundrts.lib.nofloat import PRECISION as P
    from soundrts.lib.resource import res
    from soundrts.world import World
    from soundrts.worldclient import DummyClient
    from soundrts.worldplayercomputer import Computer
    sys.argv = saved

config.mods = "crazyMod9beta10"
res.set_mods("crazyMod9beta10")
res.load_rules_and_ai()

MAP = ROOT / "mods" / "crazyMod9beta10" / "multi" / "z5.txt"
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 30
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 5
TRIES = int(sys.argv[3]) if len(sys.argv) > 3 else 6

INVISIBLE = ("couveuse", "pouponniere", "termitiere", "laboratoire_larvaire",
             "fertiliseur_transgenetique", "incubateur_demultiplicateur")

# --- instrumentation -------------------------------------------------------
_orig_send_units = Computer._send_units
_orig_cancel = None


def _patch():
    global _orig_cancel

    def _traced_send_units(self, units, place):
        dets = set(id(u) for u in self._sweep_detector_units())
        for u in units:
            if id(u) in dets and u.orders:
                o = u.orders[0]
                tgt = getattr(o, "target", None)
                print(f"    !! _send_units cancels detector {u.type_name}"
                      f"@{getattr(getattr(u,'place',None),'name',None)}"
                      f" order={o.keyword}->{getattr(tgt,'name',tgt)}"
                      f" (new place {getattr(place,'name',None)})")
        return _orig_send_units(self, units, place)

    Computer._send_units = _traced_send_units


_patch()


def run_once(seed, minutes):
    world = World([], seed)
    world._parse_map(MAP.read_text(encoding="utf-8"))
    world.square_width = int(world.square_width * P)
    world._build_map()
    clients = []
    for i, fac in enumerate(["vermine", "robotique"], start=1):
        c = DummyClient("intermediate")
        c.faction = fac
        c.alliance = str(i)
        clients.append(c)
    world.populate_map(clients, random_starts=False, equivalents=True)
    comps = [
        p for p in world.players
        if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
    ]
    robot = next(c for c in comps if c.faction == "robotique")
    zerg = next(c for c in comps if c.faction == "vermine")

    for _ in range(int(minutes * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
        world.update()
        inv = [u for u in zerg.units
               if u.is_a_building and u.type_name in INVISIBLE]
        if not inv:
            return True, world.time / 1000, None
    return False, None, robot


if __name__ == "__main__":
    for i in range(TRIES):
        ok, killed, robot = run_once(SEED, MINUTES)
        print(f"try {i}: {'PASS' if ok else 'FAIL'} killed_s={killed}", flush=True)
        if not ok:
            print("suspects:", [getattr(s, "name", None)
                                 for s in robot._hidden_base_suspect_places()])
            print("notes:", list((getattr(robot, "_hidden_building_notes", None)
                                  or {}).keys()))
            for u in robot._sweep_detector_units():
                print(f"  det {u.type_name}@{getattr(getattr(u,'place',None),'name',None)}"
                      f" orders={[(o.keyword, getattr(getattr(o,'target',None),'name',None)) for o in (u.orders or [])]}")
            break
