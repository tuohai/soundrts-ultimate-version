"""Final decision harness: one consistent measurement for several variants.

For each variant it measures, on the *user's* scenarios:

* jl3: 1 human briton vs 3 intermediate AIs (franks/chinese/mongols) —
  the exact game the user plays.  Reports, per AI, the feudal click time, the
  feudal completion time, the first *soldier* attack time and the army size
  at 15 minutes.
* jl1: 2 intermediate AIs — the regression scenario of
  ``test_ai_aoe2_dark_age_eco.py::test_jl1_intermediate_builds_mill_and_clicks_feudal``.

Everything runs in a scratch worktree; the real working copy is untouched.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import textwrap

REPO = r"D:\Documents\Downloads\Compressed\soundrts-ultimate-version-main"
WT = os.path.join(os.environ["TEMP"], "wt_final_soundrts")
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

rc, head_src, _ = run(["git", "show", f"HEAD:{TARGET_REL}"])
head_src = norm(head_src)
mine_src = norm(open(os.path.join(REPO, TARGET_REL), encoding="utf-8").read())

h_lines = head_src.split("\n")
m_lines = mine_src.split("\n")
h_map = {n: (s, e) for n, s, e in split_defs(h_lines)}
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

SOLDIERS = ("militia", "archer", "knight", "spearman", "swordsman", "hussar")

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

def soldier_attacking(c):
    for u in list(getattr(c, "units", []) or []):
        tn = getattr(u, "type_name", "") or ""
        if not any(s in tn for s in SOLDIERS):
            continue
        for o in list(getattr(u, "orders", None) or ()):
            if getattr(o, "keyword", None) in ("attack", "attack_area"):
                return True
    return False

def army(c):
    n = 0
    for u in list(getattr(c, "units", []) or []):
        tn = getattr(u, "type_name", "") or ""
        if any(s in tn for s in SOLDIERS):
            n += 1
    return n

click = {}; done = {}; atk = {}
for _ in range(int((MIN*60*1000)/VIRTUAL_TIME_INTERVAL)):
    world.update()
    for c in comps:
        f = c.faction
        if f not in click and clicking(c):
            click[f] = world.time
        if f not in done and "feudal_age" in (getattr(c, "upgrades", None) or []):
            done[f] = world.time
        if f not in atk and soldier_attacking(c):
            atk[f] = world.time
for c in comps:
    f = c.faction
    def g(d):
        v = d.get(f)
        return -1 if v is None else round(v/60000, 2)
    print(f"AI {f:9s} click={g(click):6.2f} done={g(done):6.2f} atk={g(atk):6.2f} "
          f"army15={army(c)} food={c.resources[2]//P} wood={c.resources[1]//P}")
'''

with open(os.path.join(WT, "_final_probe.py"), "w", encoding="utf-8") as f:
    f.write(PROBE)


def build(revert=(), stubs=None, use_head=False):
    out = list(h_lines if use_head else m_lines)
    if not use_head:
        for name in revert:
            ms, me = m_map[name]
            hs, he = h_map[name]
            out[ms:me] = h_lines[hs:he]
    for name, src in (stubs or {}).items():
        ms, me = m_map[name]
        out[ms:me] = textwrap.dedent(src).strip("\n").split("\n")
    return out


def measure(lines, mapname, minutes):
    with open(target, "w", encoding="utf-8", newline="") as f:
        f.write("\n".join(lines))
    r = subprocess.run(
        [sys.executable, os.path.join(WT, "_final_probe.py"), WT, mapname, str(minutes)],
        cwd=WT, capture_output=True,
    )
    return r.stdout.decode("utf-8", errors="replace"), r.returncode


def jl1_test():
    r = subprocess.run(
        [sys.executable, "-m", "pytest",
         "soundrts/tests/test_ai_aoe2_dark_age_eco.py::test_jl1_intermediate_builds_mill_and_clicks_feudal",
         "-q", "--no-header", "-p", "no:cacheprovider"],
        cwd=WT, capture_output=True,
    )
    return "PASS" if r.returncode == 0 else "FAIL"


VARIANTS = [
    ("A HEAD", (), None, True),
    ("B MINE(current)", (), None, False),
    ("G cap+follow->HEAD", ("_wood_gather_worker_cap", "_follow_plan"), None, False),
    ("H cap+follow->HEAD,hold=MINE", ("_wood_gather_worker_cap", "_follow_plan"), None, False),
    ("I cap+follow+hold->HEAD", ("_wood_gather_worker_cap", "_follow_plan",
                                 "_should_hold_extra_workers"), None, False),
]

try:
    for label, rev, stubs, use_head in VARIANTS:
        lines = build(rev, stubs, use_head)
        print(f"===== {label}")
        out1, rc1 = measure(lines, "jl1", 18)
        for ln in out1.splitlines():
            if ln.startswith("AI "):
                print("   jl1 " + ln)
        out3, rc3 = measure(lines, "jl3", 18)
        for ln in out3.splitlines():
            if ln.startswith("AI "):
                print("   jl3 " + ln)
        print(f"   jl1_test={jl1_test()}", flush=True)
finally:
    run(["git", "worktree", "remove", "--force", WT])
    print("worktree removed")
