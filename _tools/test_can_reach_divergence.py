#!/usr/bin/env python3
"""Find the first tick where the legacy and can_reach variants diverge.

Runs the same world twice (legacy path vs can_reach) and compares a
deterministic digest of the world state after each tick.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent
os.chdir(_ROOT)
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, str(_ROOT))

import warnings

warnings.simplefilter("ignore")

from bench_headless import _build_world, _silence_logs

_silence_logs()

GAME_MINUTES = float(sys.argv[1]) if len(sys.argv) > 1 else 6.0


def digest(world):
    """Order-independent digest of the world state."""
    units = 0
    hp_sum = 0
    res = 0
    for p in world.players:
        res += sum(p.resources)
        for u in p.units:
            units += 1
            hp_sum += int(getattr(u, "hp", 0) or 0)
    return (len(world.players), units, hp_sum, res, world.time)


def run(legacy: bool):
    if legacy:
        os.environ["SOUNDRTS_LEGACY_CAN_REACH"] = "1"
    else:
        os.environ.pop("SOUNDRTS_LEGACY_CAN_REACH", None)
    # Force a fresh import of the module under the right env.
    for mod in list(sys.modules):
        if mod.startswith("soundrts"):
            del sys.modules[mod]
    from bench_headless import _build_world as bw

    world = bw(
        _ROOT / "res" / "multi" / "cw1.txt", 15, "beginner", 42, all_ai=True, mods=""
    )
    return world


def main() -> int:
    limit = int(GAME_MINUTES * 60 * 1000)

    mode = os.environ.get("DIVERGENCE_MODE", "legacy-vs-new")
    if mode == "legacy-vs-legacy":
        legacy_world = run(True)
        new_world = run(True)
    elif mode == "new-vs-new":
        legacy_world = run(False)
        new_world = run(False)
    else:
        legacy_world = run(True)
        new_world = run(False)

    print("=" * 70)
    print(f"divergence hunt ({mode})")
    print("=" * 70)

    legacy_d = digest(legacy_world)
    new_d = digest(new_world)
    print(f"tick 0: legacy={legacy_d} new={new_d} same={legacy_d == new_d}")

    t = 0
    while legacy_world.time < limit:
        legacy_world.update()
        new_world.update()
        t += 1
        legacy_d = digest(legacy_world)
        new_d = digest(new_world)
        if legacy_d != new_d:
            print(f"DIVERGED at tick {t} (world.time={legacy_world.time})")
            print(f"  legacy={legacy_d}")
            print(f"  new   ={new_d}")
            # which player differs?
            for i, (lp, np) in enumerate(zip(legacy_world.players, new_world.players)):
                ld = (len(lp.units), sum(int(getattr(u, 'hp', 0) or 0) for u in lp.units),
                      tuple(lp.resources))
                nd = (len(np.units), sum(int(getattr(u, 'hp', 0) or 0) for u in np.units),
                      tuple(np.resources))
                if ld != nd:
                    print(f"  player {i}: legacy={ld} new={nd}")
            return 1
        if t % 500 == 0:
            print(f"  tick {t}: same so far ({legacy_d})")
    print(f"No divergence within {t} ticks ({GAME_MINUTES} game-minutes).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
