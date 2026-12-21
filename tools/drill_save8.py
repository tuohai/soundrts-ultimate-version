"""Trace exact save calls in cloudpickle on meadow."""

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
import io

class TracedPickler(cloudpickle.CloudPickler):
    def save_reduce(self, func, args, state=None, listitems=None, dictitems=None, statevars=None, obj=None):
        if obj is not None:
            obj_id = id(obj)
            cls = type(obj).__name__
            print(f'save_reduce obj={cls} id={obj_id} state_size={len(state) if state else 0}')
        return super().save_reduce(func, args, state=state, listitems=listitems, dictitems=dictitems, statevars=statevars, obj=obj)

buf = io.BytesIO()
try:
    TracedPickler(buf).dump(meadow)
    print(f'OK size={buf.tell()}')
except BaseException as e:
    print(f'FAIL: {type(e).__name__}: {e}')
