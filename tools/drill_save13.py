"""Test: how does an EMPTY world pickle?"""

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

# Strip everything
saved_squares = w.squares
w.squares = []
saved_objects = w.objects
w.objects = {}
saved_grid = w.grid
w.grid = {}

sys.setrecursionlimit(200000)
try:
    buf = io.BytesIO()
    cloudpickle.CloudPickler(buf).dump(w)
    print(f'EMPTY OK size={buf.tell()}')
except BaseException as e:
    print(f'EMPTY FAIL: {type(e).__name__}: {e}')
    traceback.print_exc(limit=10)

w.squares = saved_squares
w.objects = saved_objects
w.grid = saved_grid

# Test: just 1 square, no objects
sq = w.grid['0,0']
saved_sq = sq
w.squares = [sq]
w.objects = {}
w.grid = {sq.name: sq, (sq.col, sq.row): sq}

# Also strip sq's internal refs
saved_objs = sq.objects
sq.objects = []
sys.setrecursionlimit(200000)
try:
    buf = io.BytesIO()
    cloudpickle.CloudPickler(buf).dump(w)
    print(f'1 sq empty objects OK size={buf.tell()}')
except BaseException as e:
    print(f'1 sq FAIL: {type(e).__name__}: {e}')

sq.objects = saved_objs

# 1 square WITH its objects
sys.setrecursionlimit(200000)
try:
    buf = io.BytesIO()
    cloudpickle.CloudPickler(buf).dump(w)
    print(f'1 sq with objects OK size={buf.tell()}')
except BaseException as e:
    print(f'1 sq with objects FAIL: {type(e).__name__}: {e}')

w.squares = saved_squares
w.objects = saved_objects
w.grid = saved_grid
