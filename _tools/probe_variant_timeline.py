"""Variant-aware jl1/jl3 trace: click time, done time, first attack time.

Usage: python _tools/probe_variant_timeline.py [--revert f1,f2] [--stub f=srcfile] map

Applies the requested function reverts (HEAD versions) to a *scratch copy* of
the working tree, then runs the map and reports the milestones.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(r"D:\Documents\Downloads\Compressed\soundrts-ultimate-version-main")
WT = Path(os.environ["TEMP"]) / "wt_timeline_soundrts"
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
    stub_file = None
    mapname = "jl1"
    minutes = 20
    i = 0
    while i < len(args):
        a = args[i]
        if a == "--revert":
            i += 1
            revert = [x for x in args[i].split(",") if x]
        elif a == "--stub":
            i += 1
            stub_file = args[i]
        elif a == "--minutes":
            i += 1
            minutes = int(args[i])
        else:
            mapname = a
        i += 1
    if mapname.isdigit():
        minutes = int(mapname)
        mapname = "jl1"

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
    if os.environ.get("USE_HEAD_FILE") == "1":
        out_lines = list(h_lines)
    for name in revert:
        ms, me = m_map[name]
        hs, he = h_map[name]
        out_lines[ms:me] = h_lines[hs:he]
    if stub_file:
        stub_src = Path(stub_file).read_text(encoding="utf-8").split("\n")
        name = os.environ.get("STUB_NAME", "")
        if name:
            ms, me = m_map[name]
            out_lines[ms:me] = stub_src
    (WT / TARGET_REL).write_text("\n".join(out_lines), encoding="utf-8", newline="")

    probe = WT / "_variant_probe.py"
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

def attacking(c):
    for u in list(getattr(c, "units", []) or []):
        for o in list(getattr(u, "orders", None) or ()):
            if getattr(o, "keyword", None) in ("attack", "attack_area"):
                return True
    return False

click = {{}}; done = {{}}; atk = {{}}
ticks = int((MIN*60*1000)/VIRTUAL_TIME_INTERVAL)
for _ in range(ticks):
    world.update()
    for c in comps:
        if c.faction not in click and clicking(c):
            click[c.faction] = world.time
        if c.faction not in done and "feudal_age" in (getattr(c,"upgrades",None) or []):
            done[c.faction] = world.time
        if c.faction not in atk and attacking(c):
            atk[c.faction] = world.time
    if len(done) == len(comps) and len(atk) == len(comps):
        break
for c in comps:
    f = c.faction
    print(f"{{f:9s}} click={{click.get(f,-1)/60000 if click.get(f) is not None else -1:6.2f}}m "
          f"done={{done.get(f,-1)/60000 if done.get(f) is not None else -1:6.2f}}m "
          f"attack={{atk.get(f,-1)/60000 if atk.get(f) is not None else -1:6.2f}}m")
''',
        encoding="utf-8",
    )
    r = subprocess.run(
        [sys.executable, str(probe), str(WT), mapname, str(minutes)],
        cwd=str(WT), capture_output=True,
    )
    print(r.stdout.decode("utf-8", errors="replace"))
    if r.returncode != 0:
        print(r.stderr.decode("utf-8", errors="replace")[-3000:])
    run(["git", "worktree", "remove", "--force", str(WT)], REPO)
    return 0


if __name__ == "__main__":
    sys.exit(main())
