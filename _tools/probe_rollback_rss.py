# -*- coding: utf-8 -*-
"""Probe: what the rollback history really costs in resident memory.

The structural sizer in ``probe_snapshot_price.py`` reports a big number
per snapshot, but it counts *shared* objects once per snapshot and
ignores what the allocator actually holds.  The ground truth is the
process's resident set size (RSS) while a rollback session runs.

So: run a real match, let the history fill up, and measure RSS before
and after.  That is the number that decides whether rollback is
affordable on a player's machine.
"""
from __future__ import annotations

import logging
import os
import sys
import time
import warnings

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

_saved = sys.argv
sys.argv = [_saved[0] if _saved else "pytest"]
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    from soundrts.net.headless import HeadlessMatch
sys.argv = _saved

logging.disable(logging.WARNING)

try:
    import psutil
except ImportError:
    psutil = None


def rss_mb() -> float:
    """The resident set size of *this process*, in MB.

    The previous version of this probe used ``GlobalMemoryStatusEx``,
    which reports the *system-wide* memory, not this process's.  The
    numbers it produced (10 GB for a headless test) were the machine's
    memory, not the test's.
    """
    if psutil is not None:
        return psutil.Process().memory_info().rss / 1048576.0
    # Fall back to the Windows API through ctypes: GetProcessMemoryInfo.
    import ctypes
    from ctypes import wintypes

    class _PROCESS_MEMORY_COUNTERS(ctypes.Structure):
        _fields_ = [
            ("cb", wintypes.DWORD),
            ("PageFaultCount", wintypes.DWORD),
            ("PeakWorkingSetSize", ctypes.c_size_t),
            ("WorkingSetSize", ctypes.c_size_t),
            ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
            ("QuotaPagedPoolUsage", ctypes.c_size_t),
            ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
            ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
            ("PagefileUsage", ctypes.c_size_t),
            ("PeakPagefileUsage", ctypes.c_size_t),
        ]

    counters = _PROCESS_MEMORY_COUNTERS()
    counters.cb = ctypes.sizeof(counters)
    handle = ctypes.windll.kernel32.GetCurrentProcess()
    psapi = ctypes.WinDLL("psapi", use_last_error=True)
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    psapi.GetProcessMemoryInfo.restype = ctypes.c_int
    psapi.GetProcessMemoryInfo.argtypes = [
        ctypes.c_void_p,
        ctypes.POINTER(_PROCESS_MEMORY_COUNTERS),
        ctypes.c_ulong,
    ]
    ok = psapi.GetProcessMemoryInfo(
        ctypes.c_void_p(handle), ctypes.byref(counters), counters.cb
    )
    if not ok:
        raise OSError(
            "GetProcessMemoryInfo failed: %d" % ctypes.get_last_error()
        )
    return counters.WorkingSetSize / 1048576.0


def build(map_name):
    instance = HeadlessMatch(map_name=map_name, logins=("host", "guest"))
    instance.connect("host")
    instance.connect("guest")
    instance.setup_room()
    instance.build_worlds()
    return instance


def measure(map_name, frames):
    instance = build(map_name)
    try:
        host = instance.clients["host"]
        session = host.rollback_session
        manager = session.manager

        # Let the history fill up: simulate more frames than the history
        # holds, so the ring buffer is at its steady-state size.
        for _ in range(frames):
            host.simulate()

        history_len = len(manager.history)
        return {
            "rss": rss_mb(),
            "history_len": history_len,
            "history_size": manager.history_size,
        }
    finally:
        instance.close()


def main():
    print("=" * 74)
    print("The resident memory of a running rollback session")
    print("=" * 74)
    print()
    if psutil is None:
        print("  (psutil is not installed; using the Windows API instead)")
    print()
    for map_name in ("jl1", "cw1"):
        base = measure(map_name, 5)
        print("  %s" % map_name)
        print("     RSS after   5 frames : %7.1f MB" % base["rss"])
        for frames in (40, 80):
            r = measure(map_name, frames)
            print(
                "     RSS after %3d frames : %7.1f MB   (history holds %d snapshots)"
                % (frames, r["rss"], r["history_len"])
            )
        print()


if __name__ == "__main__":
    main()
