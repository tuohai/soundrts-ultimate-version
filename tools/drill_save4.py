"""Narrow: how does meadow.world cause deep recursion?"""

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

# meadow.world = w. Pickle just (meadow, world) pair without place, and see what attrs of w cause recursion.
meadow.__dict__.pop('place', None)
meadow.__dict__.pop('_previous_square', None)
meadow.__dict__['world'] = w

# Pickle just meadow - which attrs of world are walked?
# Try removing world.squares and world.objects
saved_squares = w.squares
w.squares = []
saved_objects = w.objects
w.objects = {}
try:
    blob = cloudpickle.dumps(meadow)
    print(f'world with empty squares/objects: OK size={len(blob)}')
except BaseException as e:
    print(f'empty squares/objects: FAIL: {type(e).__name__}: {e}')

w.squares = saved_squares
w.objects = saved_objects

# What about world.players?
saved_players = w.players
w.players = []
try:
    blob = cloudpickle.dumps(meadow)
    print(f'world with empty players: OK size={len(blob)}')
except BaseException as e:
    print(f'empty players: FAIL: {type(e).__name__}: {e}')

w.players = saved_players

# world._command_queue?
saved_q = w.__dict__.pop('_command_queue', None)
try:
    blob = cloudpickle.dumps(meadow)
    print(f'world without _command_queue: OK size={len(blob)}')
except BaseException as e:
    print(f'no _command_queue: FAIL: {type(e).__name__}: {e}')

if saved_q is not None:
    w.__dict__['_command_queue'] = saved_q

# world._ecs?
saved_ecs = w.__dict__.pop('_ecs', None)
try:
    blob = cloudpickle.dumps(meadow)
    print(f'world without _ecs: OK size={len(blob)}')
except BaseException as e:
    print(f'no _ecs: FAIL: {type(e).__name__}: {e}')

if saved_ecs is not None:
    w.__dict__['_ecs'] = saved_ecs

# Try world.squares[:5]
saved_squares = w.squares
w.squares = w.squares[:5]
try:
    blob = cloudpickle.dumps(meadow)
    print(f'world.squares[:5]: OK size={len(blob)}')
except BaseException as e:
    print(f'squares[:5]: FAIL: {type(e).__name__}: {e}')
w.squares = saved_squares
