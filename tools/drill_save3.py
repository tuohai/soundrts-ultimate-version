"""Find which reference causes recursion."""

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

import cloudpickle

def try_pickle(label, **kwargs):
    """Save original, set kwargs to None, pickle, restore."""
    saved = {}
    for k in kwargs:
        saved[k] = meadow.__dict__.get(k, '_MISSING_')
        if saved[k] == '_MISSING_':
            if hasattr(meadow, k):
                delattr(meadow, k)
        else:
            meadow.__dict__[k] = None
    try:
        blob = cloudpickle.dumps(meadow)
        print(f'{label}: OK size={len(blob)}')
    except BaseException as e:
        print(f'{label}: FAIL: {type(e).__name__}: {e}')
    # Restore
    for k, v in saved.items():
        if v == '_MISSING_':
            pass  # left deleted
        else:
            meadow.__dict__[k] = v

# Strip all to baseline
saved = {}
for k in ['world', 'place', '_previous_square']:
    saved[k] = meadow.__dict__.pop(k, None)

try:
    blob = cloudpickle.dumps(meadow)
    print(f'baseline (no world/place/_previous_square): OK size={len(blob)}')
except BaseException as e:
    print(f'baseline: FAIL: {type(e).__name__}: {e}')

# Add back one at a time
for attr in ['world', 'place', '_previous_square']:
    if attr == 'world':
        meadow.__dict__['world'] = w
    elif attr == 'place':
        meadow.__dict__['place'] = sq
    elif attr == '_previous_square':
        meadow.__dict__['_previous_square'] = None
    try:
        blob = cloudpickle.dumps(meadow)
        print(f'with {attr}: OK size={len(blob)}')
    except BaseException as e:
        print(f'with {attr}: FAIL: {type(e).__name__}: {e}')
    meadow.__dict__.pop(attr, None)
