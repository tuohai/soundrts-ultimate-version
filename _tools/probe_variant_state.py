"""Per-minute jl1/jl3 state for a *variant* of worldplayercomputer.py.

Usage:
    python _tools/probe_variant_state.py --minutes 16 [--revert f1,f2] [--map jl1]

Applies the requested function reverts (HEAD versions) to a scratch worktree
copy of the working tree, then prints the per-minute economy of every
intermediate AI.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(r"D:\Documents\Downloads\Compressed\soundrts-ultimate-version-main")
WT = Path(os.environ["TEMP"]) / "wt_vstate_soundrts"
TARGET_REL = "soundrts/worldplayercomputer.py"


def run(cmd, cwd):
    r = subprocess.run(cmd, cwd=str(cwd), capture_output=True)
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


def main():
    args = sys.argv[1:]
    revert = []
    mapname = "jl1"
    minutes = 16
    i = 0
    while i < len(args):
        a = args[i]
        if a == "--revert":
            i += 1
            revert = [x for x in args[i].split(",") if x]
        elif a == "--minutes":
            i += 1
            minutes = int(args[i])
        elif a == "--map":
            i += 1
            mapname = args[i]
        i += 1

    if WT.exists():
        run(["git", "worktree", "remove", "--force", str(WT)], REPO)
        shutil.rmtree(WT, ignore_errors=True)
    rc, out, err = run(["git", "worktree", "add", "--detach", str(WT), "HEAD"], REPO)
    if rc != 0:
        print(out, err)
        return 1

    rc, head_src, _ = run(["git", "show", f"HEAD:{TARGET_REL}"], REPO)
    head_src = norm(head_src)
    mine_src = norm((REPO / TARGET_REL).read_text(encoding="utf-8"))

    h_lines = head_src.split("\n")
    m_lines = mine_src.split("\n")
    h_map = {n: (s, e) for n, s, e in split_defs(h_lines)}
    m_map = {n: (s, e) for n, s, e in split_defs(m_lines)}

    out_lines = list(m_lines)
    for name in revert:
        ms, me = m_map[name]
        hs, he = h_map[name]
        out_lines[ms:me] = h_lines[hs:he]
    (WT / TARGET_REL).write_text("\n".join(out_lines), encoding="utf-8", newline="")

    probe = WT / "_vstate_probe.py"
    probe.write_text(
        f'''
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
    from soundrts.worldunit import BuildingSite
sys.argv = saved
config.mods = "aoe2"; res.set_mods("aoe2"); res.load_rules_and_ai()
MAP = ROOT / "mods" / "aoe2" / "multi" / (MAPNAME + ".txt")
world = World([], 42); world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * P); world._build_map()
facs = {{"jl1": [("britons","1"),("franks","2")],
         "jl3": [("britons","1"),("franks","2"),("chinese","3"),("mongols","4")]}}
clients = []
for f, a in facs[MAPNAME]:
    c = DummyClient("intermediate"); c.faction = f; c.alliance = a; clients.append(c)
world.populate_map(clients, random_starts=False, equivalents=True)
comps = [p for p in world.players if isinstance(p, Computer) and getattr(p,"AI_type",None)=="intermediate"]

def owned(p):
    d = {{}}
    for u in list(getattr(p, "units", []) or []):
        if isinstance(u, BuildingSite):
            t = getattr(u, "type", None)
            n = getattr(t, "__name__", None) or getattr(t, "type_name", None) or "site"
        else:
            n = getattr(u, "type_name", "?")
        d[n] = d.get(n, 0) + 1
    return d

def workers_on(p):
    c = {{}}
    for u in list(getattr(p, "_workers", []) or []):
        o = (getattr(u, "orders", None) or ())
        k = getattr(o[0], "keyword", "none") if o else "none"
        c[k] = c.get(k, 0) + 1
    return c

last = -1
for _ in range(int((MIN*60*1000)/VIRTUAL_TIME_INTERVAL)):
    world.update()
    minute = int(world.time / 60000)
    if minute == last:
        continue
    last = minute
    for c in comps:
        r = c.resources; b = owned(c)
        print(f"t={{minute:3d}}m {{c.faction:9s}} food={{r[2]//P:4d}} wood={{r[1]//P:4d}} "
              f"up={{'/'.join(c.upgrades):30s}} vill={{sum(1 for u in getattr(c,'_workers',[]) or [])}} "
              f"farm={{b.get('farm',0)+b.get('pasture',0)}} mill={{b.get('mill',0)+b.get('frank_mill',0)}} "
              f"barr={{b.get('barracks',0)+b.get('frank_barracks',0)}} "
              f"army={{sum(v for k,v in b.items() if 'militia' in k or 'archer' in k)}} "
              f"ord={{workers_on(c)}}")
''',
        encoding="utf-8",
    )
    r = subprocess.run(
        [sys.executable, str(probe), str(WT), mapname, str(minutes)],
        cwd=str(WT), capture_output=True,
    )
    print(r.stdout.decode("utf-8", errors="replace"))
    if r.returncode != 0:
        print(r.stderr.decode("utf-8", errors="replace")[-2500:])
    run(["git", "worktree", "remove", "--force", str(WT)], REPO)
    return 0


if __name__ == "__main__":
    sys.exit(main())
