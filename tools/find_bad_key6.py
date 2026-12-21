"""Per-key check in subprocess."""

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

# Try restoring each key
for k in state_save.keys():
    # Empty others first
    for k2 in state_save.keys():
        if k2 != k:
            v = state_save[k2]
            if isinstance(v, (list, dict, set, tuple)):
                state[k2] = type(v)()
    state[k] = state_save[k]

    # Write to file, run in subprocess
    with open('test_state.pkl', 'wb') as f:
        import pickle
        # Use stdlib pickle to pass the state dict; this is fast and won't crash
        pickle.dump(state, f)

# Subprocess test
import subprocess
test_script = '''
import os, sys, pickle, io, cloudpickle
sys.path.insert(0, ".")
os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'
sys.setrecursionlimit(200000)
with open('test_state.pkl', 'rb') as f:
    state = pickle.load(f)
buf = io.BytesIO()
try:
    cloudpickle.CloudPickler(buf).dump(state)
    print(f'OK {buf.tell()}')
except BaseException as e:
    print(f'FAIL {type(e).__name__}: {e}')
'''
import time
for k in state_save.keys():
    # Write state with only this key
    for k2 in state_save.keys():
        if k2 != k:
            v = state_save[k2]
            if isinstance(v, (list, dict, set, tuple)):
                state[k2] = type(v)()
    state[k] = state_save[k]
    with open('test_state.pkl', 'wb') as f:
        import pickle
        pickle.dump(state, f)
    p = subprocess.run([sys.executable, '-c', test_script], capture_output=True, text=True, timeout=20)
    rc = p.returncode
    out = p.stdout.strip().splitlines()[-1] if p.stdout.strip() else '<no output>'
    print(f'{k}: rc={rc} {out}')
