"""Find the problematic key in ms500 World state."""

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

state = w.__getstate__()

import cloudpickle
import io
sys.setrecursionlimit(200000)

# Try state directly
buf = io.BytesIO()
try:
    cloudpickle.CloudPickler(buf).dump(state)
    print(f'baseline state OK size={buf.tell()}')
    sys.exit(0)
except BaseException as e:
    print(f'baseline state FAIL: {type(e).__name__}: {e}')

# Iterate keys, empty them one by one
for k in list(state.keys()):
    saved = state[k]
    if isinstance(saved, dict):
        state[k] = {}
    elif isinstance(saved, list):
        state[k] = []
    elif isinstance(saved, set):
        state[k] = set()
    elif isinstance(saved, tuple):
        state[k] = ()
    else:
        continue
    buf = io.BytesIO()
    try:
        cloudpickle.CloudPickler(buf).dump(state)
        print(f'empty {k}: OK size={buf.tell()}')
    except BaseException as e:
        print(f'empty {k}: FAIL: {type(e).__name__}: {e}')
    state[k] = saved
