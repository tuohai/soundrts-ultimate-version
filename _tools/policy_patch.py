"""Patch-based variant matrix.

Each variant is a list of (function_name, old_snippet, new_snippet) patches
applied to the *current* working copy of worldplayercomputer.py.  Only the
patched function is rewritten; everything else stays as it is.

Measures the jl1 / jl3 feudal click time and the tracked test results.
PYTHONHASHSEED is pinned so the numbers are reproducible.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys

REPO = r"D:\Documents\Downloads\Compressed\soundrts-ultimate-version-main"
WT = os.path.join(os.environ["TEMP"], "wt_patch_soundrts")
TARGET_REL = "soundrts/worldplayercomputer.py"
ENV = dict(os.environ)
ENV["PYTHONHASHSEED"] = "0"


def run(cmd, cwd=REPO):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, env=ENV)
    return r.returncode, r.stdout.decode("utf-8", errors="replace"), r.stderr.decode(
        "utf-8", errors="replace"
    )


def norm(s):
    return s.replace("\r\n", "\n")


def split_defs(lines):
    marks = []
    for i, line in enumerate(lines):
        m = re.match(r"^    def (\w+)", line)
        if m:
            marks.append((m.group(1), i))
    out = []
    for idx, (name, start) in enumerate(marks):
        end = marks[idx + 1][1] if idx + 1 < len(marks) else len(lines)
        out.append((name, start, end))
    return out


if os.path.isdir(WT):
    run(["git", "worktree", "remove", "--force", WT])
shutil.rmtree(WT, ignore_errors=True)
rc, out, err = run(["git", "worktree", "add", "--detach", WT, "HEAD"])
if rc != 0:
    print(out, err)
    sys.exit(1)
for f in (
    "test_ai_aoe2_dark_age_eco.py",
    "test_ai_res_jl1_attack_timing.py",
    "test_ai_aoe2_jl3_no_wood_food_pingpong.py",
):
    src = os.path.join(REPO, "soundrts", "tests", f)
    dst = os.path.join(WT, "soundrts", "tests", f)
    if os.path.isfile(src):
        shutil.copyfile(src, dst)

mine_src = norm(open(os.path.join(REPO, TARGET_REL), encoding="utf-8").read())
m_lines = mine_src.split("\n")
m_map = {n: (s, e) for n, s, e in split_defs(m_lines)}
target = os.path.join(WT, TARGET_REL)

PROBE = r'''
import os, sys, warnings
from pathlib import Path
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
ROOT = Path(sys.argv[1]); MAPNAME = sys.argv[2]; MIN = int(sys.argv[3])
sys.path.insert(0, str(ROOT))
saved = sys.argv; sys.argv = [saved[0]]
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    from soundrts import config
    from soundrts.definitions import VIRTUAL_TIME_INTERVAL
    from soundrts.lib.nofloat import PRECISION as P
    from soundrts.lib.resource import res
    from soundrts.world import World
    from soundrts.worldclient import DummyClient
    from soundrts.worldplayercomputer import Computer
sys.argv = saved
config.mods = "aoe2"; res.set_mods("aoe2"); res.load_rules_and_ai()
MAP = ROOT / "mods" / "aoe2" / "multi" / (MAPNAME + ".txt")
world = World([], 42); world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * P); world._build_map()
facs = {"jl1": [("britons","1"),("franks","2")],
         "jl3": [("britons","1"),("franks","2"),("chinese","3"),("mongols","4")]}
clients = []
for f, a in facs[MAPNAME]:
    c = DummyClient("intermediate"); c.faction = f; c.alliance = a; clients.append(c)
world.populate_map(clients, random_starts=False, equivalents=True)
comps = [p for p in world.players if isinstance(p, Computer) and getattr(p,"AI_type",None)=="intermediate"]
def clicking(c):
    for u in list(getattr(c, "units", []) or []):
        for o in list(getattr(u, "orders", None) or ()):
            if getattr(o, "keyword", None) != "advance":
                continue
            t = getattr(o, "type", None)
            tn = getattr(t, "__name__", None) or getattr(t, "type_name", None)
            if tn == "feudal_age":
                return True
    return False
first = -1
for _ in range(int((MIN*60*1000)/VIRTUAL_TIME_INTERVAL)):
    world.update()
    if any(clicking(c) for c in comps):
        first = world.time; break
print("CLICK_MS", first)
'''

with open(os.path.join(WT, "_patch_probe.py"), "w", encoding="utf-8") as f:
    f.write(PROBE)


def build(patches):
    out = list(m_lines)
    for name, old, new in patches:
        s, e = m_map[name]
        text = "\n".join(out[s:e])
        if old not in text:
            raise SystemExit(f"snippet not found in {name}:\n{old}")
        out[s:e] = text.replace(old, new, 1).split("\n")
    return out


def click_min(lines, mapname, minutes):
    with open(target, "w", encoding="utf-8", newline="") as f:
        f.write("\n".join(lines))
    r = subprocess.run(
        [sys.executable, os.path.join(WT, "_patch_probe.py"), WT, mapname, str(minutes)],
        cwd=WT, capture_output=True, env=ENV,
    )
    so = r.stdout.decode("utf-8", errors="replace")
    m = re.search(r"CLICK_MS (-?\d+)", so)
    if not m:
        print("   probe failed:", r.stderr.decode("utf-8", errors="replace")[-800:])
        return None
    v = int(m.group(1))
    return None if v < 0 else round(v / 60000, 2)


def tests(names):
    r = subprocess.run(
        [sys.executable, "-m", "pytest"] + names
        + ["-q", "--no-header", "-p", "no:cacheprovider"],
        cwd=WT, capture_output=True, env=ENV,
    )
    return "PASS" if r.returncode == 0 else "FAIL"


UNIT = [
    "soundrts/tests/test_ai_aoe2_dark_age_eco.py::test_hold_villagers_while_saving_food_for_first_age",
    "soundrts/tests/test_ai_aoe2_dark_age_eco.py::test_dark_age_keeps_lumberjacks_while_feudal_food_missing",
]
JL1 = [
    "soundrts/tests/test_ai_aoe2_dark_age_eco.py::test_jl1_intermediate_builds_mill_and_clicks_feudal",
]

# --- candidate patches ------------------------------------------------------
CAP_HOLD = (
    "_wood_gather_worker_cap",
    """            if self._farm_engine_running() and self._need_farm_engine_wood():
                return max(3, n_w // 3)
            return 2""",
    """            if self._farm_engine_running() and self._need_farm_engine_wood():
                return max(3, n_w // 3)
            return 2""",
)

FARMS_5 = (
    "_target_resource_building_count",
    """                n = max(n, max(4, workers // 2))""",
    """                n = max(n, max(5, workers // 2))""",
)

FARMS_6 = (
    "_target_resource_building_count",
    """                n = max(n, max(4, workers // 2))""",
    """                n = max(n, max(6, workers // 2))""",
)

FOOD_CAP_HEAD = (
    "_send_workers_toward_resources",
    """                    cap = max(3, n_w - self._wood_gather_worker_cap(n_w))""",
    """                    cap = max(2, n_w // 2)""",
)

VARIANTS = [
    ("V0 base", []),
    ("V1 farms>=5", [FARMS_5]),
    ("V2 farms>=6", [FARMS_6]),
    ("V3 foodcap=head", [FOOD_CAP_HEAD]),
    ("V4 farms5+foodcap=head", [FARMS_5, FOOD_CAP_HEAD]),
    ("V5 farms6+foodcap=head", [FARMS_6, FOOD_CAP_HEAD]),
]

try:
    for label, patches in VARIANTS:
        lines = build(patches)
        j1 = click_min(lines, "jl1", 18)
        j3 = click_min(lines, "jl3", 20)
        print(
            f"{label:22s} jl1={str(j1):>6s}m  jl3={str(j3):>6s}m  "
            f"units={tests(UNIT)}  jl1_test={tests(JL1)}",
            flush=True,
        )
finally:
    run(["git", "worktree", "remove", "--force", WT])
    print("worktree removed")
