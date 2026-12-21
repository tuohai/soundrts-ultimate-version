"""Check if meadow.world really creates a cycle in cloudpickle."""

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

# Check: maybe meadow class itself has a self-referential MRO via definitions?
print('meadow type:', type(meadow))
print('meadow type module:', type(meadow).__module__)
print('meadow type bases:', [b.__name__ for b in type(meadow).__bases__])

# Is the class dynamically created with weird MRO?
import cloudpickle
import io

# Try pickling with persistent_id handling
buf = io.BytesIO()
try:
    cloudpickle.CloudPickler(buf).dump(meadow)
    print(f'CloudPickler ok size={buf.tell()}')
except BaseException as e:
    print(f'CloudPickler FAIL: {type(e).__name__}: {e}')

# Pickle manually with __reduce__ override
class MeadowPickler:
    def __reduce__(self):
        return (type(self), ())

# Add a class-level override?
import soundrts.worldresource as wr
orig_reduce = wr.BuildingLand.__reduce__ if hasattr(wr.BuildingLand, '__reduce__') else None
print('BuildingLand has __reduce__:', orig_reduce is not None)

# Try: what does pickle think meadow's reduce is?
print('meadow.__reduce__:', meadow.__reduce__())
