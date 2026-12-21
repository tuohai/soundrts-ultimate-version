"""Drill down into why ms500 save crashes."""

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

sq = w.grid['0,0']
print('objects on sq(0,0):')
for o in sq.objects:
    cls = type(o).__name__
    tn = getattr(o, "type_name", "?")
    print(f'  cls={cls} type_name={tn}')

# Is the meadow/reference/corpse the problem?
import cloudpickle
for i, o in enumerate(sq.objects):
    try:
        blob = cloudpickle.dumps(o)
        print(f'pickle sq.objects[{i}] ({type(o).__name__}) OK size={len(blob)}')
    except BaseException as e:
        print(f'pickle sq.objects[{i}] ({type(o).__name__}) FAIL: {type(e).__name__}: {e}')

# Try pickling sq with objects first set to []
sq.objects_orig = sq.objects
sq.objects = []
try:
    blob = cloudpickle.dumps(sq)
    print(f'pickle sq without objects OK size={len(blob)}')
except BaseException as e:
    print(f'pickle sq without objects FAIL: {type(e).__name__}: {e}')
sq.objects = sq.objects_orig

# What about state dict? Try pickle with __getstate__ manually
import pickle
state = sq.__getstate__()
state['objects'] = []
try:
    blob = pickle.dumps(state)
    print(f'pickle sq.__getstate__() with empty objects OK size={len(blob)}')
except BaseException as e:
    print(f'pickle __getstate__() with empty objects FAIL: {type(e).__name__}: {e}')
