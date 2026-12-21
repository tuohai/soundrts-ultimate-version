"""Policy matrix: measure jl1 + jl3 outcomes for several AI variants.

Each variant is a set of function replacements (or stubs) applied on top of
the working copy of soundrts/worldplayercomputer.py.  For each variant the
harness reports:

* jl1: the feudal click time of the first intermediate AI, and whether the
  jl1 dark-age regression test passes;
* jl3: the feudal click time of the first intermediate AI.

Nothing in the real working copy is modified: everything happens in a scratch
worktree.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import textwrap

REPO = r"D:\Documents\Downloads\Compressed\soundrts-ultimate-version-main"
WT = os.path.join(os.environ["TEMP"], "wt_matrix_soundrts")
TARGET_REL = "soundrts/worldplayercomputer.py"


def run(cmd, cwd=REPO):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True)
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
shutil.copyfile(
    os.path.join(REPO, "_tools", "probe_jl1_state.py"),
    os.path.join(WT, "_tools_probe_jl1_state.py"),
)

rc, head_src, _ = run(["git", "show", f"HEAD:{TARGET_REL}"])
head_src = norm(head_src)
mine_src = norm(open(os.path.join(REPO, TARGET_REL), encoding="utf-8").read())

h_lines = head_src.split("\n")
m_lines = mine_src.split("\n")
h_map = {n: (s, e) for n, s, e in split_defs(h_lines)}
m_map = {n: (s, e) for n, s, e in split_defs(m_lines)}
target = os.path.join(WT, TARGET_REL)


def build(revert=(), stubs=None):
    """revert: names restored to HEAD. stubs: {name: source} replacing a def."""
    out = list(m_lines)
    for name in revert:
        ms, me = m_map[name]
        hs, he = h_map[name]
        out[ms:me] = h_lines[hs:he]
    for name, src in (stubs or {}).items():
        ms, me = m_map[name]
        out[ms:me] = textwrap.dedent(src).strip("\n").split("\n")
    return out


PROBE = r'''
import os, sys, warnings
from pathlib import Path
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
ROOT = Path(sys.argv[1]); MAPNAME = sys.argv[2]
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
facs = {"jl1": [("britons","1"), ("franks","2")], "jl3": [("britons","1"), ("franks","2"), ("chinese","3"), ("mongols","4")]}
clients = []
for i, (f, a) in enumerate(facs[MAPNAME]):
    c = DummyClient("intermediate"); c.faction = f; c.alliance = a; clients.append(c)
world.populate_map(clients, random_starts=False, equivalents=True)
comps = [p for p in world.players if isinstance(p, Computer) and getattr(p,"AI_type",None)=="intermediate"]
def has_feudal(c):
    return "feudal_age" in (getattr(c, "upgrades", None) or [])
first = None
ticks = int((26*60*1000)/VIRTUAL_TIME_INTERVAL)
for _ in range(ticks):
    world.update()
    if any(has_feudal(c) for c in comps):
        first = world.time; break
print("FEUDAL_MS", first if first is not None else -1)
'''

with open(os.path.join(WT, "_matrix_probe.py"), "w", encoding="utf-8") as f:
    f.write(PROBE)


def measure(lines, label):
    with open(target, "w", encoding="utf-8", newline="") as f:
        f.write("\n".join(lines))
    res = {}
    for mapname in ("jl1", "jl3"):
        r = subprocess.run(
            [sys.executable, os.path.join(WT, "_matrix_probe.py"), WT, mapname],
            cwd=WT, capture_output=True,
        )
        out = r.stdout.decode("utf-8", errors="replace")
        m = re.search(r"FEUDAL_MS (-?\d+)", out)
        ms = int(m.group(1)) if m else None
        res[mapname] = None if ms is None or ms < 0 else round(ms / 60000, 2)
    # jl1 regression test
    r = subprocess.run(
        [sys.executable, "-m", "pytest",
         "soundrts/tests/test_ai_aoe2_dark_age_eco.py::test_jl1_intermediate_builds_mill_and_clicks_feudal",
         "-q", "--no-header", "-p", "no:cacheprovider"],
        cwd=WT, capture_output=True,
    )
    res["jl1_test"] = "PASS" if r.returncode == 0 else "FAIL"
    print(f"{label:44s} jl1_feudal={res['jl1']}m  jl3_feudal={res['jl3']}m  jl1_test={res['jl1_test']}", flush=True)
    return res


VARIANTS = {
    "V0 HEAD": ((), None),
    "V1 MINE": ((), None),
    "V2 MINE-revert(cap)": (("_wood_gather_worker_cap",), None),
    "V3 MINE-revert(cap,hold)": (("_wood_gather_worker_cap", "_should_hold_extra_workers"), None),
    "V4 MINE-revert(cap,hold,targetcount)": (
        ("_wood_gather_worker_cap", "_should_hold_extra_workers", "_target_resource_building_count"),
        None,
    ),
    "V5 MINE-revert(cap,hold)+no_darkfood": (
        ("_wood_gather_worker_cap", "_should_hold_extra_workers"),
        {"_dark_age_food_outranks_wood": '''
            def _dark_age_food_outranks_wood(self):
                """Disabled for the matrix: food never outranks wood."""
                return False
        '''},
    ),
}

try:
    if VARIANTS["V0 HEAD"][0] == () and VARIANTS["V0 HEAD"][1] is None:
        # V0 is the plain HEAD file
        with open(target, "w", encoding="utf-8", newline="") as f:
            f.write("\n".join(h_lines))
        print(f"{'V0 HEAD':44s} jl1_feudal=?  jl3_feudal=?  jl1_test=?", flush=True)
        measure(h_lines, "V0 HEAD")
    for label, (rev, stubs) in VARIANTS.items():
        if label == "V0 HEAD":
            continue
        measure(build(rev, stubs), label)
finally:
    run(["git", "worktree", "remove", "--force", WT])
    print("worktree removed")
