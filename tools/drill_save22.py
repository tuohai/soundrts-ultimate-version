"""Find N at which pickle breaks."""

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

# Save state then truncate
saved = w.__getstate__()
print('state has', len(saved.get('squares', [])), 'squares')

# Try pickling with truncated squares list
import cloudpickle
import io

for n_squares in [1, 10, 100, 500, 1000, 2000, 5000]:
    state2 = dict(saved)
    state2['squares'] = state2['squares'][:n_squares]
    # Also drop references to other squares in objects
    saved_objs = state2.get('objects')
    state2['objects'] = {oid: o for oid, o in list((saved_objs or {}).items())[:n_squares * 5]}

    sys.setrecursionlimit(200000)
    buf = io.BytesIO()
    try:
        cloudpickle.CloudPickler(buf).dump(state2)
        print(f'squares={n_squares}: OK size={buf.tell()}')
    except BaseException as e:
        print(f'squares={n_squares}: FAIL: {type(e).__name__}: {e}')
