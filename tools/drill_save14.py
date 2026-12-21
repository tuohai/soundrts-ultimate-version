"""Test: pickle a fresh empty World (not ms500-derived)."""

import os, sys, traceback
sys.path.insert(0, '.')
os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'

from soundrts.lib.resource import res
res.load_rules_and_ai()

from soundrts.world import World

w = World(seed=42)
print('fresh World type:', type(w))
print('fresh World MRO:', [c.__name__ for c in type(w).__mro__])

import cloudpickle
import io
sys.setrecursionlimit(200000)
buf = io.BytesIO()
try:
    cloudpickle.CloudPickler(buf).dump(w)
    print(f'fresh OK size={buf.tell()}')
except BaseException as e:
    print(f'fresh FAIL: {type(e).__name__}: {e}')

# Compare with ms500
from soundrts.mapfile import Map
from pathlib import Path
raw = Path('res/multi/ms500.txt').read_bytes()
m = Map.loads(raw, 'ms500.txt')
w2 = World(seed=42)
w2.load_and_build_map(m)
print('ms500 World type:', type(w2))
print('same type?', type(w) is type(w2))

buf2 = io.BytesIO()
try:
    cloudpickle.CloudPickler(buf2).dump(w2)
    print(f'ms500 OK size={buf2.tell()}')
except BaseException as e:
    print(f'ms500 FAIL: {type(e).__name__}: {e}')
