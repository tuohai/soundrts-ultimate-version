"""Inspect world dict to find the culprit."""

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

print('World __dict__ keys:')
for k in w.__dict__.keys():
    v = w.__dict__[k]
    cls = type(v).__name__
    extra = ''
    if cls == 'list':
        extra = f' len={len(v)}'
    elif cls == 'dict':
        extra = f' size={len(v)}'
    print(f'  {k}: {cls}{extra}')

# Check the meadow.world direct reference - is it actually the world, or something else?
print('\nmeadow.world is w:', meadow.world is w)
print('meadow.world type:', type(meadow.world).__name__)
