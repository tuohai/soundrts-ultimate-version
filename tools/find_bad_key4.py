"""Bisect to find which key has problematic entity refs."""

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

# Save original
state_save = {k: state[k] for k in state.keys()}

import cloudpickle
import io
sys.setrecursionlimit(200000)

# Try restoring one key at a time
def try_state(test_state, label):
    buf = io.BytesIO()
    try:
        cloudpickle.CloudPickler(buf).dump(test_state)
        return True, buf.tell()
    except BaseException as e:
        return False, type(e).__name__

# First, fully empty all
for k in list(state.keys()):
    v = state_save[k]
    if isinstance(v, (list, dict, set, tuple)):
        state[k] = type(v)()

# Restore one by one
for k in state_save.keys():
    state[k] = state_save[k]
    ok, info = try_state(state, k)
    if ok:
        print(f'{k}: OK size={info}')
    else:
        print(f'{k}: FAIL {info}')
    # empty again for next iteration
    if isinstance(state_save[k], (list, dict, set, tuple)):
        state[k] = type(state_save[k])()
