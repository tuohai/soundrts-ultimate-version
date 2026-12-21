"""Reproduce save_game on a fully built ms500 world with realistic state.

Mimics what _Game.run() does up to (but not including) entering the game loop,
then calls game.save() so we can isolate save behavior.
"""

import os, sys, time, traceback
from pathlib import Path

sys.path.insert(0, '.')
os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')

from soundrts.lib.log import info as log_info  # noqa
import soundrts.config as cfg
cfg.login = "tester"
cfg.init()

class _FakeServer:
    def save_game(self):
        pass
    def save_resume(self):
        pass

from soundrts.lib.resource import res
res.load_rules_and_ai()

from soundrts.mapfile import Map
from soundrts.world import World
from soundrts.game import TrainingGame, MultiplayerGame
from soundrts.worldclient import DirectClient, DummyClient
from soundrts import config as config_mod
config_mod.login = "tester"

print("Loading ms500.txt ...")
raw = Path('res/multi/ms500.txt').read_bytes()
m = Map.loads(raw, 'ms500.txt')

# TrainingGame: Single human + AI opponents
# TrainingGame signature: (map, players, factions, alliances)
# each player is a string (login); DummyClient created for non-local logins.
players = ["tester", "ai_easy"]
factions = ["RandomFaction", "RandomFaction"]
alliances = [None, None]
print("Constructing TrainingGame ...")
t0 = time.perf_counter()
game = TrainingGame(m, players, factions, alliances)
print(f"  done in {time.perf_counter()-t0:.2f}s")

# Patch world building to use ms500
print("Building world...")
t0 = time.perf_counter()
game.world = World(game._world_default_triggers(), 42)
game.world.enemy_hp_factor = 100
game.world.enemy_damage_factor = 100
game.world.coop_difficulty = ""
game.world.treaty_until_time = 0
game.world.load_and_build_map(game.map)
print(f"  load_and_build_map done in {time.perf_counter()-t0:.2f}s")

# Populate
print("Populating map ...")
t0 = time.perf_counter()
# Convert DirectClient/DummyClient for populate
clients = [game.local_client] + [DummyClient(x.login.split("ai_")[-1] if x.login.startswith("ai_") else x.login)
                                  for x in game.players[1:]]
# Actually game.players is already [local_client, DummyClient, ...]
game.world.populate_map(game.players, equivalents=False)
print(f"  populate done in {time.perf_counter()-t0:.2f}s")

game.nb_human_players = game.world.current_nb_human_players()
game._pin_scoring_player()

n_sq = len(game.world.squares)
n_obj = len(game.world.objects)
n_players = len(game.world.players)
print(f"\nFinal state: squares={n_sq}, world.objects={n_obj}, players={n_players}")

# Try save
print("\nAttempting game._write_save_to() ...")
import tempfile, sys

# Verify _Savable is the parent class
print(f"  has _write_save_to: {hasattr(game, '_write_save_to')}")
print(f"  has __getstate__: {hasattr(game, '__getstate__')}")
import soundrts.game as gamemod
print(f"  is _Savable: {isinstance(game, gamemod._Savable)}")
mro = type(game).__mro__
print(f"  MRO: {[c.__name__ for c in mro]}")

save_dir = Path(tempfile.gettempdir()) / "soundrts_test_save"
save_dir.mkdir(exist_ok=True)
save_path = save_dir / "test_save.bin"

try:
    sys.setrecursionlimit(150000)
    from soundrts.game import cloudpickle_dump_game
    t0 = time.perf_counter()

    # Set up sys.settrace to find deepest frame.
    import sys as _sys
    max_depth = [0]
    cur_depth = [0]
    def _tracer(frame, event, arg):
        if event == 'call':
            cur_depth[0] += 1
            if cur_depth[0] > max_depth[0]:
                max_depth[0] = cur_depth[0]
        elif event == 'return':
            cur_depth[0] -= 1
        return _tracer
    sys.settrace(_tracer)

    # Open file ourselves and call cloudpickle_dump_game directly
    with open(str(save_path) + ".tmp", "wb") as _save_f:
        _save_f.write(("test\n").encode("ascii"))
        import sys as _sys
        _orig = _sys.getrecursionlimit()
        _sys.setrecursionlimit(200000)
        try:
            cloudpickle_dump_game(game, _save_f, square_count=len(game.world.squares))
        finally:
            _sys.setrecursionlimit(_orig)
    sys.settrace(None)
    import os as _os
    if _os.path.exists(str(save_path)):
        _os.remove(str(save_path))
    _os.rename(str(save_path) + ".tmp", str(save_path))
    print(f"  SAVE OK in {time.perf_counter()-t0:.2f}s, size={save_path.stat().st_size if save_path.exists() else 0}")
    print(f"  max Python call depth seen during cloudpickle: {max_depth[0]}")
except BaseException as e:
    sys.settrace(None)
    print(f"  SAVE FAILED: {type(e).__name__}: {e}")
    print(f"  max depth before crash: {max_depth[0]}")
    traceback.print_exc(limit=10)

# Try restore
print("\nAttempting game.load() round-trip ...")
try:
    import pickle
    with open(save_path, "rb") as f:
        header = f.readline()
        rest = f.read()
    print(f"  file: header={header!r}, body bytes={len(rest)}")
    t0 = time.perf_counter()
    obj = pickle.loads(rest) if False else None  # too complex
    # Try with cloudpickle
    import cloudpickle
    t0 = time.perf_counter()
    obj = cloudpickle.loads(rest)
    print(f"  LOAD OK in {time.perf_counter()-t0:.2f}s, type={type(obj).__name__}")
except BaseException as e:
    print(f"  LOAD FAILED: {type(e).__name__}: {e}")
    traceback.print_exc(limit=10)

gamemod._new_save_slot_path = _orig_new_save_slot_path
