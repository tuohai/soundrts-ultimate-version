"""Test: ms500 World pickle via __getstate__ directly."""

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

# Test: cloudpickle via __getstate__ directly
state = w.__getstate__()
print('state keys:', len(state))

# First try pickling just the state
sys.setrecursionlimit(200000)
buf = io.BytesIO()
try:
    cloudpickle.CloudPickler(buf).dump(state)
    print(f'state OK size={buf.tell()}')
except BaseException as e:
    print(f'state FAIL: {type(e).__name__}: {e}')

# Now pickle just the world object (not its __dict__)
sys.setrecursionlimit(200000)
buf = io.BytesIO()
try:
    cloudpickle.CloudPickler(buf).dump(w)
    print(f'world OK size={buf.tell()}')
except BaseException as e:
    print(f'world FAIL: {type(e).__name__}: {e}')
    traceback.print_exc(limit=5)
