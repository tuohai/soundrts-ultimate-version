"""Measure the three "hold extra villagers" policies against the current
working copy (which already has the conditional dark-age wood cap).

  cur    : the working copy as it is now (relaxed hold)
  head   : the working copy with ``_should_hold_extra_workers`` reverted to HEAD
  mid    : hold the villagers only while the *food engine* is running (the AI
           owns a farm).  A town without a farm needs more villagers to build
           the mill and the first farms, so the hold is released there.

Reports the jl1 / jl3 feudal click times and the tracked test results.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import textwrap

REPO = r"D:\Documents\Downloads\Compressed\soundrts-ultimate-version-main"
WT = os.path.join(os.environ["TEMP"], "wt_hold_soundrts")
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

with open(os.path.join(WT, "_hold_probe.py"), "w", encoding="utf-8") as f:
    f.write(PROBE)

MID_HOLD = '''
    def _should_hold_extra_workers(self, n_workers, worker_type):
        """Stop extra villagers only when they spend the stockpile we are saving."""
        if n_workers < 6:
            return False
        food_cost = self._villager_food_cost(worker_type)
        res = getattr(self, "resources", None) or ()
        have = res[2] if len(res) > 2 else 0
        phases = self._plan_unmet_phase_names()
        if self._saving_food_for_age() and phases:
            pc = rules.unit_class(phases[0])
            cost = getattr(pc, "cost", None) if pc is not None else None
            if cost and self.missing_resources(cost):
                need = cost[2] if len(cost) > 2 else 0
                if self._farm_engine_running():
                    if self._villager_would_eat_the_savings(need, have, food_cost):
                        return True
                elif food_cost * 2 > have:
                    return True
        later = self._plan_unmet_phase_names(lookahead=True)
        if n_workers >= 8 and later and self._phase_saves_food(later[0]):
            pc = rules.unit_class(later[0])
            cost = getattr(pc, "cost", None) if pc is not None else None
            if cost and self.missing_resources(cost):
                need = cost[2] if len(cost) > 2 else 0
                if self._villager_would_eat_the_savings(need, have, food_cost):
                    return True
        if n_workers >= 8:
            trainer_food = self._owned_trainer_food_need()
            if trainer_food and worker_type:
                if self._villager_would_eat_the_savings(
                    trainer_food, have, food_cost
                ):
                    return True
        if not worker_type or not self._plan_expensive_wood_reserve():
            return False
        wt = rules.unit_class(worker_type)
        wcost = getattr(wt, "cost", None) or ()
        spends_gold = bool(wcost) and wcost[0]
        spends_wood = len(wcost) > 1 and wcost[1]
        if not spends_gold and not spends_wood:
            return False
        return self._would_spend_past_plan_building(wcost)
'''


def build(revert=(), stubs=None):
    out = list(m_lines)
    for name in revert:
        ms, me = m_map[name]
        hs, he = h_map[name]
        out[ms:me] = h_lines[hs:he]
    for name, src in (stubs or {}).items():
        ms, me = m_map[name]
        out[ms:me] = textwrap.dedent(src).strip("\n").split("\n")
    return out


def click_min(lines, mapname, minutes):
    with open(target, "w", encoding="utf-8", newline="") as f:
        f.write("\n".join(lines))
    r = subprocess.run(
        [sys.executable, os.path.join(WT, "_hold_probe.py"), WT, mapname, str(minutes)],
        cwd=WT, capture_output=True,
    )
    m = re.search(r"CLICK_MS (-?\d+)", r.stdout.decode("utf-8", errors="replace"))
    if not m:
        return None
    v = int(m.group(1))
    return None if v < 0 else round(v / 60000, 2)


def tests(names):
    r = subprocess.run(
        [sys.executable, "-m", "pytest"] + names
        + ["-q", "--no-header", "-p", "no:cacheprovider"],
        cwd=WT, capture_output=True,
    )
    return "PASS" if r.returncode == 0 else "FAIL"


UNIT = [
    "soundrts/tests/test_ai_aoe2_dark_age_eco.py::test_hold_villagers_while_saving_food_for_first_age",
    "soundrts/tests/test_ai_aoe2_dark_age_eco.py::test_dark_age_keeps_lumberjacks_while_feudal_food_missing",
]
JL1 = [
    "soundrts/tests/test_ai_aoe2_dark_age_eco.py::test_jl1_intermediate_builds_mill_and_clicks_feudal",
]

VARIANTS = [
    ("cur (working copy)", (), None),
    ("head hold", ("_should_hold_extra_workers",), None),
    ("mid hold", (), {"_should_hold_extra_workers": MID_HOLD}),
]

try:
    for label, rev, stubs in VARIANTS:
        lines = build(rev, stubs)
        j1 = click_min(lines, "jl1", 18)
        j3 = click_min(lines, "jl3", 20)
        print(
            f"{label:22s} jl1_click={str(j1):>6s}m  jl3_click={str(j3):>6s}m  "
            f"units={tests(UNIT)}  jl1_test={tests(JL1)}",
            flush=True,
        )
finally:
    run(["git", "worktree", "remove", "--force", WT])
    print("worktree removed")
