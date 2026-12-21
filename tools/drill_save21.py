"""Try pickle protocol 5 with persistent_id to avoid cycles."""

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

# Custom persistent_id that strips deep refs
class CycleBreaker:
    def __init__(self, world):
        self.world = world
        # Map entities to (x,y,oid) for re-linking
        self.entity_ids = {}
        for oid, o in w.objects.items():
            self.entity_ids[id(o)] = oid
        # Map squares to their location
        self.sq_locations = {}
        for sq in w.squares:
            self.sq_locations[id(sq)] = (sq.col, sq.row)

    def persistent_id(self, obj):
        # Strip World, Square, place cross-refs
        if obj is self.world:
            return ('WORLD', None)
        if isinstance(obj, type(self.world)) and hasattr(obj, 'squares') and obj is self.world:
            return ('WORLD', None)
        # Square references
        if id(obj) in self.sq_locations and isinstance(obj, type(self.world.grid.get((0,0)))):
            return ('SQUARE', self.sq_locations[id(obj)])
        return None

# Actually let's try a different approach: use cloudpickle with reduced depth

import cloudpickle
import io

# Try with just a single square's state — without cloudpickle's class resolution
sq = w.grid['0,0']

# Use plain pickle.dumps with the sq.__getstate__() directly
import pickle
state = sq.__getstate__()
print('sq state keys:', list(state.keys())[:8])

# Try plain pickle on the dict state
sys.setrecursionlimit(200000)
try:
    blob = pickle.dumps(state)
    print(f'plain pickle dict OK size={len(blob)}')
except BaseException as e:
    print(f'plain pickle dict FAIL: {type(e).__name__}: {e}')

# Try cloudpickle on dict state
sys.setrecursionlimit(200000)
try:
    blob = cloudpickle.dumps(state)
    print(f'cloudpickle dict OK size={len(blob)}')
except BaseException as e:
    print(f'cloudpickle dict FAIL: {type(e).__name__}: {e}')

# Try the whole world via cloudpickle after stripping all entity refs
for o in w.objects.values():
    if hasattr(o, 'place'):
        o.place = None
    if hasattr(o, 'world'):
        o.world = None
    if hasattr(o, '_previous_square'):
        o._previous_square = None
for sq in w.squares:
    sq.place = None
    sq.world = None

sys.setrecursionlimit(200000)
buf = io.BytesIO()
try:
    cloudpickle.CloudPickler(buf).dump(w)
    print(f'world with stripped refs OK size={buf.tell()}')
except BaseException as e:
    print(f'world FAIL: {type(e).__name__}: {e}')
