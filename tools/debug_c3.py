"""Compare starting_squares."""
import os, sys
sys.path.insert(0, '.')
os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
from pathlib import Path
from soundrts.lib.resource import res
from soundrts.mapfile import Map
from soundrts.world import World

res.load_rules_and_ai()

for map_name in ["m2.txt", "m2_3layers.txt"]:
    print(f"\n========== {map_name} ==========")
    raw = Path(f"res/multi/{map_name}").read_bytes()
    m_obj = Map.loads(raw, map_name)
    w = World(seed=42)
    w.load_and_build_map(m_obj)
    print(f"world.starting_squares: {w.starting_squares}")
    print(f"players_starts ({len(w.players_starts)}):")
    for i, ps in enumerate(w.players_starts):
        # Each ps: [resources, units, triggers, ...]
        units = ps[1] if len(ps) >= 2 else []
        for u in units[:3]:
            if isinstance(u, (list, tuple)) and len(u) >= 1:
                sq_key = u[0]
                sq = w.grid.get(sq_key)
                print(f"  P{i} first unit on sq_key={sq_key!r} -> {sq.name if sq else None}@{sq.layer if sq else '?'}")
                break
        else:
            print(f"  P{i}: no units in slot, slot[3:]={ps[3:]}")