"""Trace max stack depth during pickling."""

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

max_depth = [0]
counter = [0]

class TracedPickler(cloudpickle.CloudPickler):
    def reducer_override(self, obj):
        f = sys._getframe()
        depth = 0
        while f is not None:
            depth += 1
            f = f.f_back
        counter[0] += 1
        if depth > max_depth[0]:
            max_depth[0] = depth
        return super().reducer_override(obj)

    def save(self, obj, save_persistent_id=True):
        f = sys._getframe()
        depth = 0
        while f is not None:
            depth += 1
            f = f.f_back
        if depth > max_depth[0]:
            max_depth[0] = depth
        return super().save(obj, save_persistent_id=save_persistent_id)

sys.setrecursionlimit(200000)
buf = io.BytesIO()
try:
    TracedPickler(buf).dump(w)
    print(f'OK size={buf.tell()}, max_depth={max_depth[0]}')
except BaseException as e:
    print(f'FAIL at depth={max_depth[0]}: {type(e).__name__}: {e}')
