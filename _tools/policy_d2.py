"""Final candidate matrix (D1 / D2) — the decisive run.

Base = working copy with ``_wood_gather_worker_cap`` and
``_should_hold_extra_workers`` reverted to HEAD.

D1 = base + a *conditional* dark-age wood cap: the cap only rises above 2
     when the farm engine is really running (it owns at least one farm) AND
     it is really wood-starved.  This satisfies the tracked unit tests
     (they build no farm) while still breaking the jl3 "40 wood with 1 farm"
     deadlock.

D2 = D1 + the get-line maker (barracks) may only be placed when the wood
     reserve for the food engine survives the spend.

Reports jl1 / jl3 feudal click times and the tracked jl1 test result.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import textwrap

REPO = r"D:\Documents\Downloads\Compressed\soundrts-ultimate-version-main"
WT = os.path.join(os.environ["TEMP"], "wt_d2_soundrts")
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

with open(os.path.join(WT, "_d2_probe.py"), "w", encoding="utf-8") as f:
    f.write(PROBE)

CONDITIONAL_CAP = '''
    def _wood_gather_worker_cap(self, n_workers):
        """How many workers to put on wood. Cap of 2 is only while saving food."""
        n_w = max(1, int(n_workers or 0))
        if self._before_first_expensive_food_age():
            # The dark-age cap.  Two lumberjacks is the classic AoE2 opening.
            # The cap only rises when the *food engine* is really running
            # (it owns a farm) and is really wood-starved: a farm costs 60
            # wood and a depleted farm needs 60 more to recultivate.  Without
            # that extra wood the food engine dies and the 500-food feudal
            # click never happens (jl3: 40 wood with 1 farm for 15 minutes).
            if self._farm_engine_running() and self._need_farm_engine_wood():
                return max(3, n_w // 3)
            return 2
        if self._plan_expensive_wood_reserve(ignore_age_defer=True):
            return max(5, (n_w * 3) // 4)
        if self._need_wood_for_age_up_farms():
            return max(5, (n_w * 2) // 3)
        return max(3, n_w // 2)

    def _farm_engine_running(self):
        """True when this player owns at least one food-producing farm."""
        for u in getattr(self, "units", ()) or ():
            if getattr(u, "auto_cultivate", 0) and (
                getattr(u, "production_type", None) == "resource3"
            ):
                return True
        return False
'''

ENSURE_WITH_RESERVE = '''
    def _ensure_plan_production_building(self, type_name):
        """Start a get-line maker that can be placed now (stables before castle)."""
        from .worldrequirements import requirements_satisfied

        buildable = self._worker_buildable_type_names()
        candidates = []
        for maker in rules.get_makers(type_name) or ():
            mc = rules.unit_class(maker)
            if mc is None:
                continue
            try:
                if issubclass(mc, Worker):
                    continue
            except TypeError:
                continue
            if self.nb(maker) > 0 or self.future_nb(maker) > 0:
                return True
            cost = getattr(mc, "cost", None) or ()
            if not any(c > 0 for c in cost):
                continue
            if not requirements_satisfied(self, getattr(mc, "requirements", ()) or ()):
                continue
            candidates.append(maker)
        if not candidates:
            return False
        for maker in candidates:
            if maker in buildable:
                mc = rules.unit_class(maker)
                cost = getattr(mc, "cost", None) or () if mc is not None else ()
                stores = tuple(getattr(mc, "storable_resource_types", ()) or ())
                if self._warehouse_spend_blocked_by_wood_reserve(cost, stores=stores):
                    return False
                return bool(self.get(1, maker))
        return bool(self.get(1, candidates[0]))
'''

VARIANTS = [
    ("D  base", {}, ()),
    ("D1 conditional-cap", {"_wood_gather_worker_cap": CONDITIONAL_CAP}, ()),
    ("D2 D1+ensure-reserve", {"_wood_gather_worker_cap": CONDITIONAL_CAP,
                              "_ensure_plan_production_building": ENSURE_WITH_RESERVE}, ()),
]


def build(stubs):
    out = list(m_lines)
    for name in BASE_REVERT:
        ms, me = m_map[name]
        hs, he = h_map[name]
        out[ms:me] = h_lines[hs:he]
    for name, src in stubs.items():
        ms, me = m_map[name]
        out[ms:me] = textwrap.dedent(src).strip("\n").split("\n")
    return out


def click_min(lines, mapname, minutes):
    with open(target, "w", encoding="utf-8", newline="") as f:
        f.write("\n".join(lines))
    r = subprocess.run(
        [sys.executable, os.path.join(WT, "_d2_probe.py"), WT, mapname, str(minutes)],
        cwd=WT, capture_output=True,
    )
    m = re.search(r"CLICK_MS (-?\d+)", r.stdout.decode("utf-8", errors="replace"))
    if not m:
        return None
    v = int(m.group(1))
    return None if v < 0 else round(v / 60000, 2)


def unit_tests():
    r = subprocess.run(
        [sys.executable, "-m", "pytest",
         "soundrts/tests/test_ai_aoe2_dark_age_eco.py::test_hold_villagers_while_saving_food_for_first_age",
         "soundrts/tests/test_ai_aoe2_dark_age_eco.py::test_dark_age_keeps_lumberjacks_while_feudal_food_missing",
         "-q", "--no-header", "-p", "no:cacheprovider"],
        cwd=WT, capture_output=True,
    )
    return "PASS" if r.returncode == 0 else "FAIL"


def jl1_test():
    r = subprocess.run(
        [sys.executable, "-m", "pytest",
         "soundrts/tests/test_ai_aoe2_dark_age_eco.py::test_jl1_intermediate_builds_mill_and_clicks_feudal",
         "-q", "--no-header", "-p", "no:cacheprovider"],
        cwd=WT, capture_output=True,
    )
    return "PASS" if r.returncode == 0 else "FAIL"


try:
    for label, stubs, _ in VARIANTS:
        lines = build(stubs)
        j1 = click_min(lines, "jl1", 18)
        j3 = click_min(lines, "jl3", 20)
        print(
            f"{label:22s} jl1_click={str(j1):>6s}m  jl3_click={str(j3):>6s}m  "
            f"units={unit_tests()}  jl1_test={jl1_test()}",
            flush=True,
        )
finally:
    run(["git", "worktree", "remove", "--force", WT])
    print("worktree removed")
