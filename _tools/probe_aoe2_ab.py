"""AoE2 jl3: A/B for the new fallback production / requirement backfill.

Runs the AoE2 mod's intermediate AI on jl3 with a fixed PYTHONHASHSEED,
once with both new mechanisms disabled (BASE) and once enabled (BOTH),
and compares the army size / food / gold over time.

The AoE2 AI must not be disturbed: its plan is a classic dark-age -> feudal
-> castle build order and the new fallback must not spam units or break
the age-up.
"""
from __future__ import annotations

import logging
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHILD = ROOT / "_tools" / "_probe_aoe2_ab_child.py"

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
from soundrts.lib.resource import res
from soundrts.world import World
from soundrts.worldclient import DirectClient, DummyClient
from soundrts.worldplayercomputer import Computer
sys.argv = saved

config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()

MAP = ROOT / "mods" / "aoe2" / "multi" / "jl3.txt"
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 15
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 42
MODE = sys.argv[3] if len(sys.argv) > 3 else "none"

if MODE == "base":
    Computer._fallback_train_army_when_plan_stalled = lambda self: False
    Computer._ensure_missing_requirement_buildings = lambda self: False

from soundrts.worldunit import Soldier

class _Stub:
    def queue_srv_event(self, *a, **k): pass
    def __getattr__(self, name): return lambda *a, **k: None

world = World([], SEED)
world._parse_map(MAP.read_text(encoding="utf-8"))
from soundrts.lib.nofloat import PRECISION as P
world.square_width = int(world.square_width * P)
world._build_map()
faction = rules.factions[0] if rules.factions else "human_faction"
human = DirectClient("idle_human", None)
human.faction = faction
human.alliance = "1"
human.interface = _Stub()
cpu = DummyClient("intermediate")
cpu.faction = faction
cpu.alliance = "2"
world.populate_map([human, cpu], random_starts=False)
ai_p = list(world.players)[1]

next_report = 0
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    if world.time < next_report:
        continue
    next_report += 60000
    arm = [u for u in ai_p.units if isinstance(u, Soldier)]
    counts = {}
    for u in arm:
        counts[u.type_name] = counts.get(u.type_name, 0) + 1
    workers = len(list(getattr(ai_p, "_workers", ()) or ()))
    line = ai_p._plan[ai_p._line_nb] if getattr(ai_p, "_plan", None) else None
    print(f"t={world.time//1000} army={len(arm)} workers={workers} "
          f"food={ai_p.resources[2]//1000} gold={ai_p.resources[0]//1000} "
          f"line={ai_p._line_nb} {line!r} units={counts}")
'''


def main():
    CHILD.write_text(CHILD_SRC, encoding="utf-8")
    minutes = int(os.environ.get("AOE2_MINUTES", "15"))
    seeds = [int(x) for x in os.environ.get(
        "AOE2_SEEDS", "42 7 1").split()]
    env = dict(os.environ)
    env["PYTHONHASHSEED"] = env.get("CRAZY_HASHSEED", "0")
    results = {}
    for mode in ("base", "both"):
        print(f"\\n=== AoE2 jl3 mode={mode} ===", flush=True)
        for seed in seeds:
            r = subprocess.run(
                [sys.executable, str(CHILD), str(minutes), str(seed), mode],
                capture_output=True, text=True, env=env, cwd=str(ROOT),
            )
            out = [ln for ln in r.stdout.splitlines() if ln.startswith("t=")]
            if not out:
                print(f"  seed={seed} ERROR rc={r.returncode}")
                print(r.stderr[-1500:])
                continue
            print(f"  --- seed {seed} ---")
            for ln in out:
                print("   ", ln)
            results.setdefault(mode, []).append(out)
    print("\\n=== compare last row (army / gold) ===")
    for mode in ("base", "both"):
        for i, seed in enumerate(seeds):
            rows = results.get(mode, [])
            if i < len(rows):
                print(f"{mode:<5} seed={seed:<5} {rows[i][-1]}")


if __name__ == "__main__":
    main()
