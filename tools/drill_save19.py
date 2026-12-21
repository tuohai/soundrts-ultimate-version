"""Strip everything, then add back what's needed."""

import os, sys, traceback
sys.path.insert(0, '.')
os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'
from pathlib import Path
from soundrts.lib.resource import res
from soundrts.mapfile import Map
from soundrts.world import World

res.load_rules_and_ai()
raw = Path('res/multi/ms500.txt').read_bytes()
m = Map.loads(raw, 'ms500.txt')
w = World(seed=42)
w.load_and_build_map(m)

import cloudpickle
import io

# Strip all entity.place and world refs
saved = {}
for o in w.objects.values():
    saved[id(o)] = (o.world, getattr(o, 'place', None), getattr(o, '_previous_square', None))
    o.world = None
    if hasattr(o, 'place'):
        o.place = None
    if hasattr(o, '_previous_square'):
        o._previous_square = None

# Pickle a single square with stripped entity refs
sq = w.grid['0,0']
saved_sq = (sq.place, sq.world)
sq.place = None
sq.world = None

sys.setrecursionlimit(200000)
buf = io.BytesIO()
try:
    cloudpickle.CloudPickler(buf).dump(sq)
    print(f'single sq OK size={buf.tell()}')
except BaseException as e:
    print(f'single sq FAIL: {type(e).__name__}: {e}')

sq.place = saved_sq[0]
sq.world = saved_sq[1]

# Try the world
sys.setrecursionlimit(200000)
buf = io.BytesIO()
try:
    cloudpickle.CloudPickler(buf).dump(w)
    print(f'world OK size={buf.tell()}')
except BaseException as e:
    print(f'world FAIL: {type(e).__name__}: {e}')

# Restore
for oid, (wld, plc, prev) in saved.items():
    for o in w.objects.values():
        if id(o) == oid:
            o.world = wld
            if hasattr(o, 'place'):
                o.place = plc
            if hasattr(o, '_previous_square'):
                o._previous_square = prev
            break
