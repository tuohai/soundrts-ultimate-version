"""Bisect in subprocess to survive crashes."""

import os, sys, subprocess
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

# Subprocess script
subprocess_script = '''
import os, sys, json
sys.path.insert(0, "."
os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'
import cloudpickle
import io
sys.setrecursionlimit(200000)
state = json.loads(sys.stdin.read())
state = {k: v for k, v in state.items()}
buf = io.BytesIO()
try:
    cloudpickle.CloudPickler(buf).dump(state)
    print("OK", buf.tell())
except BaseException as e:
    print("FAIL", type(e).__name__)
'''

# Just test which key is the problem
import cloudpickle
import io
sys.setrecursionlimit(200000)

# Try baseline
state_save = {k: state[k] for k in state.keys()}

# Empty everything
for k in list(state.keys()):
    v = state_save[k]
    if isinstance(v, (list, dict, set, tuple)):
        state[k] = type(v)()

def try_pickle():
    buf = io.BytesIO()
    try:
        cloudpickle.CloudPickler(buf).dump(state)
        return True, buf.tell()
    except BaseException as e:
        return False, type(e).__name__

# Bisect by half
def bisect(keys_to_test):
    if not keys_to_test:
        return []
    print(f'Testing {len(keys_to_test)} keys...')
    saved_state = {k: state[k] for k in keys_to_test}
    # Empty all
    for k in keys_to_test:
        v = saved_state[k]
        if isinstance(v, (list, dict, set, tuple)):
            state[k] = type(v)()
    ok, info = try_pickle()
    if not ok:
        print(f'empty {keys_to_test}: FAIL')
        return keys_to_test  # bisect deeper
    # All empty works. Try restoring all
    for k in keys_to_test:
        state[k] = saved_state[k]
    ok, info = try_pickle()
    if not ok:
        print(f'all restored FAIL')
        return keys_to_test  # one of these is the problem
    # All works. Bisect
    print(f'all {keys_to_test} OK size={info}')
    return []

# Empty all first, then bisect
ok, info = try_pickle()
print(f'empty all OK size={info}')

# Find the problematic key by enabling subsets
for k in state_save.keys():
    state[k] = state_save[k]  # restore
    ok, info = try_pickle()
    if ok:
        print(f'  only {k}: OK size={info}')
    else:
        print(f'  only {k}: FAIL')
    # empty again
    if isinstance(state_save[k], (list, dict, set, tuple)):
        state[k] = type(state_save[k])()
