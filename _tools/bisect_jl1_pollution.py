# -*- coding: utf-8 -*-
"""Bisect which earlier test pollutes the jl1 feudal test."""
import subprocess
import sys

TEST = "soundrts/tests/test_ai_aoe2_dark_age_eco.py::test_jl1_intermediate_builds_mill_and_clicks_feudal"
PRE = [
    "soundrts/tests/test_achievements.py",
    "soundrts/tests/test_achievements_menu_navigation.py",
    "soundrts/tests/test_active_objects_order.py",
]


def run(args):
    r = subprocess.run(
        [sys.executable, "-m", "pytest", *args, "-q", "--no-header"],
        capture_output=True, encoding="utf-8", errors="replace",
    )
    return r.returncode


def collect(path):
    r = subprocess.run(
        [sys.executable, "-m", "pytest", path, "--collect-only", "-q", "--no-header"],
        capture_output=True, encoding="utf-8", errors="replace",
    )
    names = []
    for line in r.stdout.splitlines():
        line = line.strip()
        if line.startswith(path + "::"):
            names.append(line)
    return names


def main():
    all_tests = []
    for p in PRE:
        names = collect(p)
        print(f"{p}: {len(names)} tests", flush=True)
        all_tests.extend(names)

    # baseline
    rc = run([TEST])
    print("baseline jl1 alone:", "PASS" if rc == 0 else "FAIL", flush=True)
    if rc != 0:
        return

    # find the minimal polluting subset by trying each pre-file
    for p in PRE:
        rc = run([p, TEST])
        print(f"{p} + jl1:", "PASS" if rc == 0 else "FAIL", flush=True)

    # try adding files cumulatively
    args = []
    for p in PRE:
        args.append(p)
        rc = run([*args, TEST])
        print(f"cumulative {args[-1]}:", "PASS" if rc == 0 else "FAIL", flush=True)
        if rc != 0:
            break


if __name__ == "__main__":
    main()
