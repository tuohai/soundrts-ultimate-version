"""Strip EVERYTHING to find what's deeply nested."""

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

# Strip entity.world and entity.place
saved = {}
for o in w.objects.values():
    saved[id(o)] = (o.world, o.place)
    o.world = None
    o.place = None

# Strip also world.players, world.squares (try just 5)
saved_squares = w.squares
w.squares = w.squares[:5]
saved_objects = w.objects
w.objects = {oid: o for oid, o in list(w.objects.items())[:10]}

sys.setrecursionlimit(200000)
try:
    buf = io.BytesIO()
    cloudpickle.CloudPickler(buf).dump(w)
    print(f'squares[:5] objects[:10] OK size={buf.tell()}')
except BaseException as e:
    print(f'squares[:5] FAIL: {type(e).__name__}: {e}')

# Restore
w.squares = saved_squares
w.objects = saved_objects
for oid, (wld, plc) in saved.items():
    for o in w.objects.values():
        if id(o) == oid:
            o.world = wld
            o.place = plc
            break
