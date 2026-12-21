# -*- coding: utf-8 -*-
"""Narrow the res-beginner regression inside _send_workers_toward_resources.

Applies the four hunks of that function one at a time onto HEAD and runs the
failing test after each one.
"""
from __future__ import annotations

import os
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


head_src = norm(
    subprocess.run(
        ["git", "show", "HEAD:soundrts/worldplayercomputer.py"],
        cwd=REPO,
        capture_output=True,
    ).stdout.decode("utf-8")
)
mine_src = read(TARGET)


def run_test():
    r = subprocess.run(
        [sys.executable, "-m", "pytest", TEST, "-q"],
        cwd=REPO,
        capture_output=True,
        text=True,
    )
    return r.returncode == 0


HUNKS = [
    (
        "H1 food cap = non-lumberjacks",
        """                elif (
                    resource_index == 2
                    and self._age_up_needs_food()
                    and not self._keep_lumberjacks()
                ):
                    cap = max(2, n_w // 2)""",
        """                elif resource_index == 2 and (
                    self._dark_age_food_outranks_wood()
                    or (
                        self._age_up_needs_food()
                        and not self._keep_lumberjacks()
                    )
                ):
                    cap = max(3, n_w - self._wood_gather_worker_cap(n_w))""",
    ),
    (
        "H2 all_caps table",
        """            caps[resource_index] = cap

        def _gather_resource_index(u):""",
        """            caps[resource_index] = cap

        all_caps = dict(caps)
        if 1 not in all_caps:
            all_caps[1] = self._wood_gather_worker_cap(n_w)
        if 2 not in all_caps:
            if self._dark_age_food_outranks_wood() or (
                self._age_up_needs_food() and not self._keep_lumberjacks()
            ):
                all_caps[2] = max(3, n_w - self._wood_gather_worker_cap(n_w))
            else:
                all_caps[2] = max(2, n_w // 2)

        def _gather_resource_index(u):""",
    ),
    (
        "H3 guard uses all_caps",
        """                    if (
                        current_idx in caps
                        and counts.get(current_idx, 0) <= caps[current_idx]
                    ):
                        continue""",
        """                    if (
                        current_idx in all_caps
                        and counts.get(current_idx, 0) <= all_caps[current_idx]
                    ):
                        continue""",
    ),
    (
        "H4 keep lumberjacks when farm engine needs wood",
        """                    if (
                        resource_index != 1
                        and current_idx == 1
                        and self._keep_lumberjacks()
                    ):
                        continue""",
        """                    if (
                        resource_index != 1
                        and current_idx == 1
                        and (
                            self._keep_lumberjacks()
                            or self._need_farm_engine_wood()
                        )
                    ):
                        continue""",
    ),
]

try:
    for label, old, new in HUNKS:
        cand = head_src
        if old not in cand:
            print(f"{label:48s} -> SKIP (pattern not found)")
            continue
        cand = cand.replace(old, new, 1)
        write(TARGET, cand)
        ok = run_test()
        print(f"{label:48s} -> {'PASS' if ok else 'FAIL'}")
finally:
    write(TARGET, mine_src)
    print("restored my working-tree version")
