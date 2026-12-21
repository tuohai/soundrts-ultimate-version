"""res jl1: A/B for the new fallback production / requirement backfill.

Runs the standard-ruleset intermediate AI on jl1 with a fixed
PYTHONHASHSEED, once with both new mechanisms disabled (BASE) and once
enabled (BOTH), and compares the digest tick by tick.

The standard ruleset must not be disturbed: its plan is a classic
dark-age build order and the fallback must not spam units or break the
age-up.
"""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHILD = ROOT / "_tools" / "_probe_res_ab_child.py"

CHILD_SRC = '''
import logging, os, sys, warnings
from pathlib import Path
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
saved = sys.argv
sys.argv = [sys.argv[0]]
warnings.simplefilter("ignore")
logging.disable(logging.WARNING)
from soundrts import config
from soundrts.definitions import VIRTUAL_TIME_INTERVAL, rules
from soundrts.lib.nofloat import PRECISION as P
from soundrts.lib.resource import res
from soundrts.world import World
from soundrts.worldclient import DirectClient, DummyClient
from soundrts.worldplayercomputer import Computer
sys.argv = saved

config.mods = ""
res.set_mods("")
res.load_rules_and_ai()

MAP = ROOT / "res" / "multi" / "jl1.txt"
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 10
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 42
MODE = sys.argv[3] if len(sys.argv) > 3 else "none"

if MODE == "base":
    Computer._fallback_train_army_when_plan_stalled = lambda self: False
    Computer._ensure_missing_requirement_buildings = lambda self: False

faction = rules.factions[0] if rules.factions else "human_faction"
world = World([], SEED)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * P)
world._build_map()

class _Stub:
    def queue_srv_event(self, *a, **k): pass
    def __getattr__(self, n): return lambda *a, **k: None

human = DirectClient("idle_human", None)
human.faction = faction
human.alliance = "1"
human.interface = _Stub()
cpu = DummyClient("intermediate")
cpu.faction = faction
cpu.alliance = "2"
world.populate_map([human, cpu], random_starts=False)
comp = [p for p in world.players
        if isinstance(p, Computer)][0]

for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    r = tuple(int(x) for x in comp.resources)
    army = tuple(sorted(getattr(u, "type_name", "?") for u in comp.units
                        if not getattr(u, "is_a_building", False)))
    blds = tuple(sorted(getattr(u, "type_name", "?") for u in comp.units
                        if getattr(u, "is_a_building", False)))
    print(f"DIGEST {world.time} {r} {comp._line_nb} {army} {blds}")
'''


def run(mode, minutes, seed):
    env = dict(os.environ)
    env["PYTHONHASHSEED"] = "0"
    r = subprocess.run(
        [sys.executable, str(CHILD), str(minutes), str(seed), mode],
        capture_output=True, text=True, env=env, cwd=str(ROOT),
        encoding="utf-8", errors="replace",
    )
    digests = [
        ln for ln in r.stdout.splitlines() if ln.startswith("DIGEST ")
    ]
    return digests, r


def main():
    minutes = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    seeds = [int(s) for s in sys.argv[2].split(",")] if len(sys.argv) > 2 else [42]
    for seed in seeds:
        base, rb = run("base", minutes, seed)
        both, rbo = run("both", minutes, seed)
        print(f"=== seed {seed}: base={len(base)} digests, both={len(both)} ===")
        if not base or not both:
            print("  no digests!")
            print(rb.stdout[-1000:], rb.stderr[-1000:])
            print(rbo.stdout[-1000:], rbo.stderr[-1000:])
            continue
        n = min(len(base), len(both))
        diff = None
        for i in range(n):
            if base[i] != both[i]:
                diff = i
                break
        if diff is None:
            print("  IDENTICAL for all common ticks")
        else:
            print(f"  first difference at digest {diff}")
            print(f"    base: {base[diff]}")
            print(f"    both: {both[diff]}")


if __name__ == "__main__":
    main()
