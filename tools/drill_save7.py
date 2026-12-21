"""Trace depth as cloudpickle processes meadow."""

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
import pickle
import io

# Trampoline save() to count depth
depth_count = [0]
max_d = [0]
orig_save = None

class TracedPickler(cloudpickle.CloudPickler):
    def save(self, obj, save_persistent_id=True):
        depth_count[0] += 1
        if depth_count[0] > max_d[0]:
            max_d[0] = depth_count[0]
            if depth_count[0] % 1000 == 0:
                print(f'  depth={depth_count[0]}, type={type(obj).__name__}')
        try:
            return super().save(obj, save_persistent_id=save_persistent_id)
        finally:
            depth_count[0] -= 1

buf = io.BytesIO()
try:
    TracedPickler(buf).dump(meadow)
    print(f'OK size={buf.tell()}, max_depth={max_d[0]}')
except BaseException as e:
    print(f'FAIL at depth={depth_count[0]} (max={max_d[0]}): {type(e).__name__}: {e}')
