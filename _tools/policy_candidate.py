"""Final candidate policy matrix.

Base = the working copy with ``_wood_gather_worker_cap`` and
``_should_hold_extra_workers`` reverted to HEAD (that alone restores the
tracked unit tests' expectations: the dark-age wood cap is 2 again and the
villagers are held at 8 while banking the age-up food).

Then it measures a few candidate tweaks on top:

  F1  food drop-off (mill/pasture) is exempt from the barracks wood reserve
      while the first expensive food age is still unpaid
  F2  F1 + a bigger farm base while the age-up food is being banked

Reports, for jl1 and jl3: the feudal click time per AI, and whether the
tracked jl1 regression test passes.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import textwrap

REPO = r"D:\Documents\Downloads\Compressed\soundrts-ultimate-version-main"
WT = os.path.join(os.environ["TEMP"], "wt_fc_soundrts")
TARGET_REL = "soundrts/worldplayercomputer.py"
BASE_REVERT = ("_wood_gather_worker_cap", "_should_hold_extra_workers")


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

with open(os.path.join(WT, "_fc_probe.py"), "w", encoding="utf-8") as f:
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


def click_min(lines, mapname, minutes):
    with open(target, "w", encoding="utf-8", newline="") as f:
        f.write("\n".join(lines))
    r = subprocess.run(
        [sys.executable, os.path.join(WT, "_fc_probe.py"), WT, mapname, str(minutes)],
        cwd=WT, capture_output=True,
    )
    m = re.search(r"CLICK_MS (-?\d+)", r.stdout.decode("utf-8", errors="replace"))
    if not m:
        return None
    v = int(m.group(1))
    return None if v < 0 else round(v / 60000, 2)


def jl1_test():
    r = subprocess.run(
        [sys.executable, "-m", "pytest",
         "soundrts/tests/test_ai_aoe2_dark_age_eco.py::test_jl1_intermediate_builds_mill_and_clicks_feudal",
         "-q", "--no-header", "-p", "no:cacheprovider"],
        cwd=WT, capture_output=True,
    )
    return "PASS" if r.returncode == 0 else "FAIL"


FOOD_DROPOFF_EXEMPT = '''
    def _warehouse_spend_blocked_by_wood_reserve(self, warehouse_cost, stores=None):
        """True if this drop-off would steal wood needed for a get-line building."""
        cost = warehouse_cost or ()
        wood_cost = cost[1] if len(cost) > 1 else 0
        if wood_cost <= 0:
            return False
        stores = tuple(stores or ())
        # The food drop-off (mill / pasture) is the prerequisite of every
        # farm, i.e. of the food that pays for the age-up.  While the first
        # expensive food age is still unpaid, the food engine must never be
        # blocked by a military wood reserve.
        if "resource3" in stores and self._before_first_expensive_food_age():
            return False
        return self._warehouse_spend_blocked_by_wood_reserve_base(
            warehouse_cost, stores=stores
        )

    def _warehouse_spend_blocked_by_wood_reserve_base(self, warehouse_cost, stores=None):
        cost = warehouse_cost or ()
        wood_cost = cost[1] if len(cost) > 1 else 0
        stores = tuple(stores or ())
        later = self._later_age_startable_production_wood()
        res = getattr(self, "resources", None) or ()
        wood = res[1] if len(res) > 1 else 0
        unlock_w = self._next_plan_phase_building_wood_need()
        if unlock_w and wood - wood_cost < unlock_w:
            return True
        if (
            stores
            and "resource2" not in stores
            and (
                self._wood_below_pending_building()
                or (later and wood < later)
                or (later and wood - wood_cost < later)
            )
        ):
            return True
        reserve = self._plan_expensive_wood_reserve(ignore_age_defer=True)
        if not reserve:
            return False
        if wood - wood_cost >= reserve:
            return False
        if stores and "resource2" in stores:
            return False
        if not self._owns_get_line_production_building():
            return True
        if not stores or "resource2" in stores:
            return wood * 5 >= reserve * 4
        return True
'''

MORE_FARMS = '''
    def _target_resource_building_count(self, resource_index):
        workers = max(1, len(self._workers))
        if resource_index == 2:
            n = max(2, workers // 4)
            if self._age_up_needs_food() and not self._wood_below_pending_building():
                n = max(n, max(6, workers // 2))
            elif self._saving_for_first_expensive_age():
                n = max(n, max(6, workers // 2))
            return n
        if resource_index == 0:
            return max(1, workers // 8)
        return 1
'''

VARIANTS = [
    ("D  base(cap+hold=HEAD)", (), None),
    ("F1 +food-dropoff-exempt", (), {"_warehouse_spend_blocked_by_wood_reserve": FOOD_DROPOFF_EXEMPT}),
    ("F2 F1+farms>=6", (), {"_warehouse_spend_blocked_by_wood_reserve": FOOD_DROPOFF_EXEMPT,
                            "_target_resource_building_count": MORE_FARMS}),
]

try:
    for label, extra_rev, stubs in VARIANTS:
        lines = build(BASE_REVERT + tuple(extra_rev), stubs)
        j1 = click_min(lines, "jl1", 18)
        j3 = click_min(lines, "jl3", 20)
        t = jl1_test()
        print(
            f"{label:26s} jl1_click={str(j1):>6s}m  jl3_click={str(j3):>6s}m  jl1_test={t}",
            flush=True,
        )
finally:
    run(["git", "worktree", "remove", "--force", WT])
    print("worktree removed")
