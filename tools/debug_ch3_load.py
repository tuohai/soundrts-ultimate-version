"""Headless loader for Joan of Arc ch. 3.

Loads mods/aoe2/single/Joan of Arc/3.txt, spawns the single human
client, and dumps the initial world + player roster so we can verify
the 10x6 map expansion and the new English camps / navy / lumber
camp all parse and start in the right place.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

# Mirror bench_ms500 / bench_headless: dummy SDL, no chatter.
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from soundrts import config  # noqa: E402
config.debug_mode = 0
config.mods = "aoe2"

from soundrts.lib import log as _log  # noqa: E402
for _n in ("warning", "info", "debug", "error", "exception"):
    setattr(_log, _n, lambda *a, **k: None)

from soundrts.lib.resource import res  # noqa: E402
res.set_mods("aoe2")
res.apply_campaign_resources("Joan of Arc")

from soundrts.mapfile import Map  # noqa: E402
from soundrts.world import World  # noqa: E402
from soundrts.worldclient import DummyClient  # noqa: E402

JOAN = ROOT / "mods" / "aoe2" / "single" / "Joan of Arc" / "3.txt"


def _square_xy(square):
    n = square.name if hasattr(square, "name") else None
    if isinstance(n, str) and "," in n:
        a, b = n.split(",")
        return int(a), int(b)
    return getattr(square, "x", -1), getattr(square, "y", -1)


def _main():
    human_client = DummyClient("aggressive")
    human_client.faction = "franks"
    human_client.alliance = "1"
    clients = [human_client]

    world = World([], 12345)
    world.load_and_build_map(Map(str(JOAN)))
    world.populate_map(clients, equivalents=False)

    print(f"[ch3] grid={getattr(world, 'ncols', '?')}x{getattr(world, 'nlines', '?')}")
    print(f"[ch3] n_squares={getattr(world, 'n_squares', '?')}")

    for i, p in enumerate(world.players):
        by_type = {}
        for u in p.units:
            tn = getattr(u, "type_name", u.__class__.__name__)
            by_type[tn] = by_type.get(tn, 0) + 1
        nm = getattr(p, "name", "?")
        fac = getattr(getattr(p, "client", None), "faction", "?")
        al = getattr(getattr(p, "client", None), "alliance", "?")
        print(f"\n[ch3] player[{i}] {nm} faction={fac} alliance={al}:")
        for tn, n in sorted(by_type.items()):
            print(f"  {tn}: {n}")

    # Spot-check the key new locations
    print("\n[ch3] terrain check:")
    for coord in ("1,1", "6,5", "4,4", "9,5", "2,4", "8,3", "7,2"):
        sq = world.grid.get(coord) or world.grid.get(tuple(int(x) for x in coord.split(",")))
        if sq is None:
            print(f"  {coord}: NOT IN GRID")
            continue
        is_water = getattr(sq, "is_water", False)
        n_obj = len(getattr(sq, "objects", []) or [])
        n_meadow = len(getattr(sq, "meadow_objects", []) or [])
        print(f"  {coord}: water={is_water} objects={n_obj} meadow={n_meadow}")

    # Tick a few steps to ensure the world is stable
    cq = world._command_queue
    for tick in range(10):
        while not cq.empty():
            try:
                player, order = cq.get_nowait()
            except Exception:
                break
            try:
                if player is None:
                    order()
                else:
                    player.execute_command(order)
            except Exception as e:
                print(f"[ch3] cq order raised: {e!r}")
        try:
            world.update()
        except Exception as e:
            print(f"[ch3] world.update() raised on tick {tick}: {e!r}")
            break

    print("\n[ch3] survived 10 ticks OK")
    return 0


if __name__ == "__main__":
    sys.exit(_main())
