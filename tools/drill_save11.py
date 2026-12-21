"""Try plain pickle.dumps(world) with custom __getstate__."""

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

# Manually call cloudpickle but on a stripped version of world
import cloudpickle
import io

# Save world but strip all entity.world references
class Stripped:
    pass

saved_worlds = {}
for o in w.objects.values():
    saved_worlds[id(o)] = o.world
    o.world = None

buf = io.BytesIO()
sys.setrecursionlimit(200000)
try:
    cloudpickle.CloudPickler(buf).dump(w)
    print(f'OK size={buf.tell()}')
except BaseException as e:
    print(f'FAIL: {type(e).__name__}: {e}')
    traceback.print_exc(limit=10)

# Restore
for oid, wld in saved_worlds.items():
    for o in w.objects.values():
        if id(o) == oid:
            o.world = wld
            break
