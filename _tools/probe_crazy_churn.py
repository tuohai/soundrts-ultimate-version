"""crazyMod: measure order churn on the units heading for the hidden hatchery.

If _eventually_attack -> _send_units cancels the handle-bound 'attack' order
every AI tick and re-issues 'go', the unit restarts its path constantly and
never arrives.  Count cancels per unit per tick.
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
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 8
SEED = int(sys.argv[2]) if len(sys.argv) else 42

CANCEL = {}
_orig_cancel = None


def _install_cancel():
    global _orig_cancel
    from soundrts.worldunit import worldbase
    _orig_cancel = worldbase.Unit.cancel_all_orders

    def _cancel(self, *a, **k):
        head = self.orders[0] if self.orders else None
        kw = getattr(head, "keyword", None)
        if kw == "attack":
            tid = getattr(getattr(head, "target", None), "id", None)
            if tid == "132":  # the couveuse
                CANCEL[self.id] = CANCEL.get(self.id, 0) + 1
        return _orig_cancel(self, *a, **k)

    worldbase.Unit.cancel_all_orders = _cancel


_install_cancel()

world = World([], SEED)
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

for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()

print("cancels of the handle-bound attack order per unit:")
for uid, n in sorted(CANCEL.items(), key=lambda kv: -kv[1])[:20]:
    print(f"  unit {uid}: {n} cancels")
print(f"total units affected: {len(CANCEL)}")
if CANCEL:
    span = int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)
    print(f"avg cancels per unit over {MINUTES} min: "
          f"{sum(CANCEL.values()) / len(CANCEL):.1f}")
