# -*- coding: utf-8 -*-
"""Bisect: apply my changed functions one at a time onto HEAD.

For each changed function, patch HEAD's copy with mine and run the failing
res-beginner test.  The first function that turns the test red is the
culprit.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys

REPO = r"D:\Documents\Downloads\Compressed\soundrts-ultimate-version-main"
TARGET = os.path.join(REPO, "soundrts", "worldplayercomputer.py")
TEST = (
    "soundrts/tests/test_ai_res_jl1_barracks.py"
    "::test_res_jl1_beginner_reaches_feudal_or_barracks"
)


def norm(s):
    return s.replace("\r\n", "\n")


def read(p):
    with open(p, encoding="utf-8") as f:
        return norm(f.read())


def write(p, s):
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(s)


head_src = subprocess.run(
    ["git", "show", "HEAD:soundrts/worldplayercomputer.py"],
    cwd=REPO,
    capture_output=True,
).stdout.decode("utf-8")
head_src = norm(head_src)
mine_src = read(TARGET)

FN_RE = re.compile(r"^    def (\w+)")


def function_spans(src):
    lines = src.split("\n")
    marks = []
    for i, line in enumerate(lines):
        m = FN_RE.match(line)
        if m:
            marks.append((m.group(1), i))
    spans = {}
    for idx, (name, start) in enumerate(marks):
        end = marks[idx + 1][1] if idx + 1 < len(marks) else len(lines)
        spans[name] = (start, end, lines)
    return spans


def get_fn(src, name):
    spans = function_spans(src)
    if name not in spans:
        return None
    start, end, lines = spans[name]
    return "\n".join(lines[start:end])


def replace_fn(dst_src, name, new_text):
    spans = function_spans(dst_src)
    start, end, lines = spans[name]
    out = lines[:start] + new_text.split("\n") + lines[end:]
    return "\n".join(out)


def run_test():
    r = subprocess.run(
        [sys.executable, "-m", "pytest", TEST, "-q"],
        cwd=REPO,
        capture_output=True,
        text=True,
    )
    return r.returncode == 0, r.stdout[-1500:]


CHANGED = [
    "_choose_gather_target_compute",
    "_defer_plan_get_token_compute",
    "_ensure_deposit_supply",
    "_follow_plan",
    "_idle_workers_gather",
    "_keep_lumberjacks",
    "_plan_production_type_names_compute",
    "_play_body",
    "_resource_low_threshold_compute",
    "_resource_need_ratio_compute",
    "_send_workers_toward_resources",
    "_storage_type_for_resource",
    "_target_resource_building_count",
    "_warehouse_spend_blocked_by_wood_reserve",
    "_wood_gather_worker_cap",
    "_would_spend_past_plan_building",
]

NEW_FUNCS = [
    "_dark_age_food_outranks_wood",
    "_dark_age_food_still_short",
    "_dispatch_workers_to_farm_engine_wood",
    "_farm_engine_needs_wood",
    "_farm_engine_wood_need",
    "_farm_engine_wood_need_compute",
    "_has_dedicated_storage_for_resource",
    "_is_owned_farm",
    "_iter_dark_age_next_wave_makers",
    "_need_farm_engine_wood",
    "_recultivate_keeps_wood_reserve",
    "_resolve_resource_conflict",
    "_saving_for_first_expensive_age",
    "_token_startable_in_current_age",
    "_token_startable_in_current_age_compute",
]

try:
    ok, out = run_test()
    print(f"HEAD baseline: {'PASS' if ok else 'FAIL'}")

    # Apply all new functions first (they must exist), then bisect the changed ones.
    base = head_src
    for name in NEW_FUNCS:
        text = get_fn(mine_src, name)
        if text is None:
            continue
        base = base + "\n\n" + text

    for name in CHANGED:
        text = get_fn(mine_src, name)
        if text is None:
            continue
        cand = replace_fn(base, name, text)
        write(TARGET, cand)
        ok, out = run_test()
        print(f"{name:45s} -> {'PASS' if ok else 'FAIL'}")
        if not ok:
            print("---- failure detail ----")
            print(out[-1200:])
            break
finally:
    write(TARGET, mine_src)
    print("restored my working-tree version")
