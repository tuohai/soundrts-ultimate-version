"""Focused matrix on the current working copy.

Base = working copy with ``_wood_gather_worker_cap`` reverted to HEAD
(always 2 lumberjacks in the dark age).  ``_should_hold_extra_workers`` is
already at the HEAD semantics in the working copy.

Variants:
  B    base
  P1  base + the barracks (get-line maker) may only be placed while the
      food engine's wood reserve survives the spend
  P2  base + the dark-age food cap equals HEAD's (n_w // 2) instead of
      "everyone who is not a lumberjack"
  P3  P1 + P2
  P4  base + the food drop-off (mill) is exempt from the wood reserve while
      the first expensive food age is unpaid

Reports the jl1 / jl3 feudal click times and the tracked test results.
PYTHONHASHSEED is pinned.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import textwrap

REPO = r"D:\Documents\Downloads\Compressed\soundrts-ultimate-version-main"
WT = os.path.join(os.environ["TEMP"], "wt_p_soundrts")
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

with open(os.path.join(WT, "_p_probe.py"), "w", encoding="utf-8") as f:
    f.write(PROBE)

ENSURE_RESERVE = '''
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

HEAD_FOOD_CAP = '''
    def _send_workers_toward_resources(self, resource_indices, max_workers=None):
        """Reassign a few workers to gather specifically needed resources (e.g. farm food)."""
        if not resource_indices:
            return
        indices = list(resource_indices)
        n_w = max(1, len(getattr(self, "_workers", ()) or ()))
        caps = {}
        for resource_index in indices:
            cap = max_workers
            if cap is None:
                if resource_index == 1:
                    cap = self._wood_gather_worker_cap(n_w)
                elif (
                    resource_index == 2
                    and self._age_up_needs_food()
                    and not self._keep_lumberjacks()
                ):
                    cap = max(2, n_w // 2)
                elif (
                    resource_index == 0
                    and "resource1" in self._age_up_missing_resource_types()
                    and not self._keep_lumberjacks()
                ):
                    cap = max(2, n_w // 3)
                else:
                    cap = 2
            caps[resource_index] = cap

        def _gather_resource_index(u):
            if u.orders and u.orders[0].keyword == "gather":
                return self._target_resource_index(u.orders[0].target)
            return None

        counts = {i: 0 for i in indices}
        for u in getattr(self, "_workers", ()) or ():
            idx = _gather_resource_index(u)
            if idx in counts:
                counts[idx] += 1

        for resource_index in indices:
            cap = caps[resource_index]
            sent = 0
            for u in self._workers:
                if sent >= cap:
                    break
                if getattr(u, "is_inside", False):
                    continue
                if u.orders and u.orders[0].keyword in ("build", "repair"):
                    continue
                if u.orders and u.orders[0].keyword == "pickup":
                    current = u.orders[0].target
                    if resource_index in self._item_resource_indices(current):
                        sent += 1
                        continue
                if u.orders and u.orders[0].keyword == "gather":
                    current = u.orders[0].target
                    current_idx = self._target_resource_index(current)
                    if current_idx == resource_index:
                        if (
                            resource_index == 1
                            and self._wood_almost_covers_plan_building()
                        ):
                            sent += 1
                            continue
                        sent += 1
                        continue
                target = self._choose_gather_target(u, [resource_index])
                if target is None:
                    continue
                if u.orders and u.orders[0].keyword == "gather":
                    if u.orders[0].target is target:
                        sent += 1
                        continue
                u.take_order(["gather", target.id], forget_previous=False)
                sent += 1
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
        [sys.executable, os.path.join(WT, "_p_probe.py"), WT, mapname, str(minutes)],
        cwd=WT, capture_output=True, env=ENV,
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

BASE_REVERT = ("_wood_gather_worker_cap",)
VARIANTS = [
    ("B   base", (), None),
    ("P1  +ensure-reserve", (), {"_ensure_plan_production_building": ENSURE_RESERVE}),
    ("P2  +head food cap", (), {"_send_workers_toward_resources": HEAD_FOOD_CAP}),
    ("P3  P1+P2", (), {"_ensure_plan_production_building": ENSURE_RESERVE,
                       "_send_workers_toward_resources": HEAD_FOOD_CAP}),
]

try:
    for label, rev, stubs in VARIANTS:
        lines = build(BASE_REVERT + tuple(rev), stubs)
        j1 = click_min(lines, "jl1", 18)
        j3 = click_min(lines, "jl3", 20)
        print(
            f"{label:20s} jl1={str(j1):>6s}m  jl3={str(j3):>6s}m  "
            f"units={tests(UNIT)}  jl1_test={tests(JL1)}",
            flush=True,
        )
finally:
    run(["git", "worktree", "remove", "--force", WT])
    print("worktree removed")
