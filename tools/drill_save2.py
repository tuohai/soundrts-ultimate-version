"""Drill down into why meadow pickling fails."""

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
meadow = sq.objects[0]
print('meadow cls:', type(meadow).__name__)
print('meadow dict keys:', list(meadow.__dict__.keys()))

# Try pickling a stripped meadow
import cloudpickle

# Strip heavy references
saved_state = meadow.__dict__.copy()
print('saved meadow state keys:', list(saved_state.keys()))

# Try pickling without place
meadow.place = None
meadow.world = None
meadow.player = None
meadow.player_id = getattr(meadow, 'player_id', None)
try:
    blob = cloudpickle.dumps(meadow)
    print(f'meadow without refs OK size={len(blob)}')
except BaseException as e:
    print(f'FAIL: {type(e).__name__}: {e}')
    traceback.print_exc(limit=8)

# Check class hierarchy
print('meadow MRO:', [c.__name__ for c in type(meadow).__mro__])

# Try pickling just the class
try:
    blob = cloudpickle.dumps(type(meadow))
    print(f'meadow class OK size={len(blob)}')
except BaseException as e:
    print(f'meadow class FAIL: {type(e).__name__}: {e}')

# Try pickling with __reduce__
try:
    blob = pickle.dumps(meadow)
    print(f'pickle.dumps meadow OK size={len(blob)}')
except BaseException as e:
    print(f'pickle.dumps meadow FAIL: {type(e).__name__}: {e}')

# Trace: try a single attribute
import sys
import copy
meadow2 = copy.copy(meadow)
print(f'meadow2 is meadow: {meadow2 is meadow}')
try:
    blob = cloudpickle.dumps(meadow2)
    print(f'copy OK size={len(blob)}')
except BaseException as e:
    print(f'copy FAIL: {type(e).__name__}: {e}')
