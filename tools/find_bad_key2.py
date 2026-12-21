"""Test state without squares."""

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

# Save
state_save = dict(state)
state['squares'] = []
state['objects'] = {}

buf = io.BytesIO()
try:
    cloudpickle.CloudPickler(buf).dump(state)
    print(f'empty squares+objects OK size={buf.tell()}')
except BaseException as e:
    print(f'empty FAIL: {type(e).__name__}: {e}')
