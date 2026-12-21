"""Per-key check via cloudpickle dump to file."""

import os, sys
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
state_save = {k: state[k] for k in state.keys()}

# Empty all
for k in list(state.keys()):
    v = state_save[k]
    if isinstance(v, (list, dict, set, tuple)):
        state[k] = type(v)()

import cloudpickle
import io
sys.setrecursionlimit(200000)

# Try restoring each key
def try_pickle_state(s):
    buf = io.BytesIO()
    try:
        cloudpickle.CloudPickler(buf).dump(s)
        return True, buf.tell()
    except BaseException as e:
        return False, type(e).__name__

ok, info = try_pickle_state(state)
print(f'baseline empty: {ok} {info}')

# Test each key
for k in state_save.keys():
    print(f'Testing {k}...')
    sys.stdout.flush()
    # Empty all others
    for k2 in state_save.keys():
        if k2 != k:
            v = state_save[k2]
            if isinstance(v, (list, dict, set, tuple)):
                state[k2] = type(v)()
    # Restore this key
    state[k] = state_save[k]
    ok, info = try_pickle_state(state)
    print(f'{k}: {ok} {info}')
    sys.stdout.flush()
