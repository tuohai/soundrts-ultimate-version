"""Test fresh World with stripped __dict__."""

import os, sys, traceback
sys.path.insert(0, '.')
os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'

from soundrts.lib.resource import res
res.load_rules_and_ai()

from soundrts.world import World

w = World(seed=42)

import cloudpickle
import io
sys.setrecursionlimit(200000)

# Try with full world
buf = io.BytesIO()
try:
    cloudpickle.CloudPickler(buf).dump(w)
    print(f'full OK size={buf.tell()}')
except BaseException as e:
    print(f'full FAIL: {type(e).__name__}: {e}')

# Try with completely empty dict
saved = dict(w.__dict__)
w.__dict__.clear()
buf = io.BytesIO()
try:
    cloudpickle.CloudPickler(buf).dump(w)
    print(f'empty OK size={buf.tell()}')
except BaseException as e:
    print(f'empty FAIL: {type(e).__name__}: {e}')
w.__dict__.update(saved)

# Add back key by key
saved_keys = list(w.__dict__.keys())
for k in saved_keys:
    if k in w.__dict__:
        del w.__dict__[k]

for k in saved_keys:
    v = saved[k]
    w.__dict__[k] = v
    buf = io.BytesIO()
    try:
        cloudpickle.CloudPickler(buf).dump(w)
        print(f'add {k}: OK size={buf.tell()}')
    except BaseException as e:
        print(f'add {k} ({type(v).__name__}): FAIL: {type(e).__name__}: {e}')
        # remove that key and continue
        del w.__dict__[k]
