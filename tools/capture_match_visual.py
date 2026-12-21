"""Boot a real jl1 TrainingGame and capture one Ctrl+F2 frame (main map + minimap)."""

from __future__ import annotations

import os
import sys
import warnings

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, ROOT)
_map_arg = sys.argv[1] if len(sys.argv) > 1 else "jl1.txt"
sys.argv = [sys.argv[0]]

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame

pygame.init()
pygame.display.init()
pygame.display.set_mode((960, 640))

from soundrts import clientmedia
from soundrts.clientgameentity import EntityView
from soundrts.clientgamegridview import GridView
from soundrts.game import TrainingGame
from soundrts.lib import screen as screen_mod
from soundrts.mapfile import Map
from soundrts.world import World

# Force display surface into game screen module
screen_mod._screen = pygame.display.get_surface()
clientmedia._fullscreen = True  # display_is_active path if used later


class _Server:
    def __init__(self, player):
        self.player = player


class _Iface:
    def __init__(self, player, world):
        self.server = _Server(player)
        self.player = player
        self.world = world
        self.group = []
        self.order = None
        self.target = None
        self.zoom_mode = False
        self.zoom = None
        self.place = player.place if getattr(player, "place", None) else None
        self.x = 0.0
        self.y = 0.0
        self.o = 0
        self.xcmax = world.nb_columns - 1
        self.ycmax = world.nb_lines - 1
        self.square_width = world.square_width / 1000.0
        self.dobjets = {}
        self.mouse_select_origin = None
        self.collision_debug = False
        self.already_asked_to_quit = False
        self.end_loop = False
        self.scouted_squares = set(getattr(player, "observed_squares", ()) or ())
        if not hasattr(player, "allied"):
            player.allied = []
        self.grid_view = GridView(self)

    def coords_in_map(self, place):
        if place is None:
            return 0, 0
        return place.col, place.row


def main():
    map_path = os.path.join("res", "multi", _map_arg)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        m = Map(map_path)
        game = TrainingGame(m, ["test", "easy"], ["human", "orc"], ["1", "2"])
        game.record_replay = False
        game.world = World(game.default_triggers, game.seed)
        game.world.load_and_build_map(m)
        game.world.populate_map(game.players, equivalents=True)

    print(f"Map: {map_path}, nb_layers={game.world.nb_layers}")
    wplayers = list(game.world.players)
    print(f"Players: {len(wplayers)}")
    for i, p in enumerate(wplayers):
        units = list(getattr(p, "units", ()) or ())
        places = set()
        for u in units:
            pl = getattr(u, "place", None)
            if pl is not None:
                places.add(f"{pl.name}@{pl.layer}")
        print(f"  P{i} ({type(p).__name__}): units={len(units)}, places={places}")
    return 0
    human = next(
        (
            p
            for p in wplayers
            if getattr(p, "is_human", False)
            or "Human" in type(p).__name__
            or getattr(p, "login", "") == "test"
        ),
        wplayers[0],
    )
    print("human_player", type(human).__name__, getattr(human, "login", None), "units", len(getattr(human, "units", []) or []))
    # Ensure vision includes starting area
    if hasattr(human, "observed_squares"):
        for u in list(getattr(human, "units", ()) or ()):
            pl = getattr(u, "place", None)
            if pl is not None:
                human.observed_squares.add(pl)
                if hasattr(human, "observed_before_squares"):
                    human.observed_before_squares.add(pl)

    iface = _Iface(human, game.world)
    # Prefer starting square as place
    units = list(getattr(human, "units", ()) or ())
    if units and getattr(units[0], "place", None) is not None:
        iface.place = units[0].place
        iface.x = float(units[0].x) / 1000.0
        iface.y = float(units[0].y) / 1000.0
    assert hasattr(iface, "x"), "iface missing x"

    # Fog-filtered objects: everything on observed squares (same idea as client sync)
    observed = set(getattr(human, "observed_squares", ()) or ())
    if not observed and iface.place is not None:
        observed = {iface.place}
        human.observed_squares = observed

    objs = []
    for p in game.world.players:
        objs.extend(list(getattr(p, "units", ()) or ()))
    # also resources / meadows on squares
    for sq in game.world.squares:
        for o in list(getattr(sq, "objects", ()) or ()):
            if o not in objs:
                objs.append(o)

    for o in objs:
        pl = getattr(o, "place", None)
        if pl is None:
            continue
        if observed and pl not in observed and pl not in getattr(
            human, "observed_before_squares", ()
        ):
            # still include own units
            if getattr(o, "player", None) is not human:
                continue
        oid = getattr(o, "id", None)
        if oid is None:
            continue
        iface.dobjets[oid] = EntityView(iface, o)

    # Count kinds before draw
    kinds = {"unit": 0, "building": 0, "resource": 0, "land": 0, "other": 0}
    gv = iface.grid_view
    for o in iface.dobjets.values():
        k = gv._object_kind(o)
        kinds[k] = kinds.get(k, 0) + 1

    gv.display()
    surf = screen_mod.get_screen()
    out = os.path.join(ROOT, "tmp_match_visual.png")
    pygame.image.save(surf, out)

    # Sample non-terrain colorful pixels (rough)
    greenish = redish = yellowish = 0
    w, h = surf.get_size()
    for y in range(0, h, 4):
        for x in range(0, w, 4):
            r, g, b, *rest = surf.get_at((x, y))
            if g > 160 and r < 120 and b < 140:
                greenish += 1
            if r > 180 and g < 120 and b < 120:
                redish += 1
            if r > 180 and g > 150 and b < 120:
                yellowish += 1

    print("map", map_path)
    print("dobjets", len(iface.dobjets), "kinds", kinds)
    print("own_units", len(units))
    print("R_radius_global", __import__("soundrts.clientgamegridview", fromlist=["R"]).R)
    print("square_view_width", gv.square_view_width)
    print("pixel_samples greenish", greenish, "redish", redish, "yellowish", yellowish)
    print("saved", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
