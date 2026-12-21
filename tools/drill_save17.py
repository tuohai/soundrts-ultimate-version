"""Override save_global to find what classes are processed."""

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
import types

class TracedPickler(cloudpickle.CloudPickler):
    def reducer_override(self, obj):
        cls_name = type(obj).__name__
        if isinstance(obj, type):
            cls_name = obj.__name__
        elif cls_name in ('function', 'method'):
            cls_name = f'{cls_name}:{getattr(obj, "__name__", "?")}'
        # Count frames at entry
        import sys
        f = sys._getframe()
        depth = 0
        while f is not None:
            depth += 1
            f = f.f_back
        print(f'[depth={depth}] reducer_override obj={cls_name}')
        return super().reducer_override(obj)

# First, try just pickling the World object, not the world state
buf = io.BytesIO()
try:
    TracedPickler(buf).dump(w)
    print(f'OK size={buf.tell()}')
except BaseException as e:
    print(f'FAIL: {type(e).__name__}: {e}')
