# -*- coding: utf-8 -*-
"""Probe engine behaviours needed for the ch6 defence redesign."""
import sys

sys.path.insert(0, ".")

# --- 1) Does ch2's west_east_paths really include the right edge? ---
from pathlib import Path
import re

def parse_coord(token):
    t = token.strip().strip(",")
    if "," in t:
        parts = t.split(",")
        return (int(parts[0]), int(parts[1])) if len(parts) == 2 else None
    m = re.match(r"^([a-z]+)([0-9]+)$", t)
    if not m:
        return None
    col = 0
    for ch in m.group(1):
        col = col * 26 + (ord(ch) - ord("a") + 1)
    return col, int(m.group(2))

for name in ("2.txt", "4.txt", "6.txt"):
    text = (Path("mods/aoe2/single/Joan of Arc") / name).read_text(encoding="utf-8")
    n_cols = n_lines = 0
    we, sn = [], []
    for raw in text.splitlines():
        line = raw.split(";", 1)[0].strip()
        if not line:
            continue
        if line.startswith("nb_columns "):
            n_cols = int(line.split()[1])
        elif line.startswith("nb_lines "):
            n_lines = int(line.split()[1])
        elif line.startswith("west_east_paths ") or line.startswith("west_east "):
            for tok in line.split()[1:]:
                p = parse_coord(tok)
                if p:
                    we.append(p)
        elif line.startswith("south_north_paths ") or line.startswith("south_north "):
            for tok in line.split()[1:]:
                p = parse_coord(tok)
                if p:
                    sn.append(p)
    bad_we = [p for p in we if p[0] == n_cols]
    bad_sn = [p for p in sn if p[1] == n_lines]
    print(f"{name}: {n_cols}x{n_lines}  we_edge={bad_we[:4]} sn_edge={bad_sn[:4]}")
    print(f"   we count={len(we)} sn count={len(sn)}  max_we_x={max(p[0] for p in we)} max_sn_y={max(p[1] for p in sn)}")

# --- 2) var condition syntax ---
from soundrts.trigger_script import eval_var_condition, set_var
print()
print("eval_var_condition source:")
import inspect
print(inspect.getsource(eval_var_condition)[:2500])
