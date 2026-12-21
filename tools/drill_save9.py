"""Trace exact save calls in cloudpickle on meadow — track all save() calls."""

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

counter = [0]

class TracedPickler(cloudpickle.CloudPickler):
    def save(self, obj, save_persistent_id=True):
        counter[0] += 1
        if counter[0] <= 5 or counter[0] % 1000 == 0:
            cls = type(obj).__name__
            print(f'[{counter[0]}] save obj={cls}')
        return super().save(obj, save_persistent_id=save_persistent_id)

buf = io.BytesIO()
try:
    TracedPickler(buf).dump(meadow)
    print(f'OK size={buf.tell()}, total_saves={counter[0]}')
except BaseException as e:
    print(f'FAIL at save #{counter[0]}: {type(e).__name__}: {e}')
