"""Test pickle directly without cloudpickle to isolate."""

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

import pickle
import io

# Plain pickle (not cloudpickle)
meadow.world = None
meadow.place = None
try:
    blob = pickle.dumps(meadow)
    print(f'pickle.dumps (no world, no place) OK size={len(blob)}')
except BaseException as e:
    print(f'pickle FAIL: {type(e).__name__}: {e}')

# With world but using __reduce_ex__ override?
meadow.world = w
meadow.place = sq

# Just try without place
meadow.place = None
try:
    blob = pickle.dumps(meadow)
    print(f'pickle.dumps (with world, no place) OK size={len(blob)}')
except BaseException as e:
    print(f'pickle FAIL: {type(e).__name__}: {e}')

# Trace where it gets stuck with world set
meadow.world = w
meadow.place = None

import sys as _sys
_sys.setrecursionlimit(50000)
try:
    blob = pickle.dumps(meadow)
    print(f'pickle.dumps (world only) OK size={len(blob)}')
except RecursionError as e:
    print(f'pickle RecursionError: {e}')
except BaseException as e:
    print(f'pickle FAIL: {type(e).__name__}: {e}')

# What if we don't reference world but only one square? world doesn't have to walk all squares.
saved_squares = w.squares
w.squares = []
saved_objects = w.objects
w.objects = {}
saved_players = w.players
w.players = []
try:
    blob = pickle.dumps(meadow)
    print(f'pickle.dumps (empty world) OK size={len(blob)}')
except BaseException as e:
    print(f'pickle FAIL: {type(e).__name__}: {e}')

w.squares = saved_squares
w.objects = saved_objects
w.players = saved_players
