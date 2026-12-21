"""Split the AoE2 intermediate first military wave into militia-only + attack.

The first military ``get`` line was atomic, e.g. ``get 4 militia 8 aoe_archer``.
``get`` only completes when *every* pair is satisfied, so the whole wave was
blocked behind Feudal Age (500 food) + archery_range (175 wood) + 440 gold.
The AI therefore never reached the ``attack`` line and never attacked.

Split it into:

    get 4 militia          <- Dark-Age trainable (barracks needs only town_center)
    attack                <- early harassment with cheap militia
    get 8 aoe_archer       <- Feudal wave, reached after the age-up
    attack

Only the *intermediate* difficulty blocks are touched; beginner/advanced/
expert/nightmare keep their current structure.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AI = ROOT / "mods" / "aoe2" / "ai.txt"

TEXT = AI.read_text(encoding="utf-8")

# ``get N militia <rest>`` -> ``get N militia`` / attack / ``get <rest>``
MIL_LINE = re.compile(
    r"^(?P<indent>[ \t]*)get (?P<n>\d+) militia(?P<rest>[ \t]+.*)?$",
)

# Only touch the first military get line of each *_intermediate block.
BLOCK = re.compile(r"^def (\w+_intermediate)$", re.M)

blocks = list(BLOCK.finditer(TEXT))
print(f"intermediate blocks: {len(blocks)}")

out = []
pos = 0
changed = 0
for i, m in enumerate(blocks):
    end = blocks[i + 1].start() if i + 1 < len(blocks) else len(TEXT)
    head = TEXT[pos : m.end()]
    body = TEXT[m.end() : end]
    pos = end

    lines = body.splitlines(keepends=True)
    # Find the first get line that mentions militia.
    target = None
    for j, ln in enumerate(lines):
        s = ln.rstrip("\n")
        if s.lstrip().startswith("get ") and "militia" in s:
            target = j
            break
    if target is None:
        out.append(head)
        out.append(body)
        continue

    s = lines[target].rstrip("\n")
    mm = MIL_LINE.match(s)
    if not mm:
        print(f"  !! unparsed: {s!r}")
        out.append(head)
        out.append(body)
        continue

    indent = mm.group("indent")
    n = mm.group("n")
    rest = (mm.group("rest") or "").strip()

    new_lines = [f"{indent}get {n} militia"]
    # The wave after the militia is the Feudal/expensive part.
    new_lines.append(f"{indent}attack")
    if rest:
        new_lines.append(f"{indent}get {rest}")
    lines[target : target + 1] = [ln + "\n" for ln in new_lines]
    changed += 1
    out.append(head)
    out.append("".join(lines))

new_text = "".join(out)
print(f"rewritten blocks: {changed}")

if "--write" in sys.argv:
    AI.write_text(new_text, encoding="utf-8")
    print("written")
else:
    # Show a preview of the first 3 rewrites.
    shown = 0
    for i, m in enumerate(blocks):
        if shown >= 3:
            break
        end = blocks[i + 1].start() if i + 1 < len(blocks) else len(TEXT)
        body = new_text[m.end() : end]
        if "get 4 militia\n" in body or "get 6 militia\n" in body:
            print(f"\n--- {m.group(1)} ---")
            for ln in body.splitlines()[:22]:
                print(f"  {ln}")
            shown += 1
