"""Audit Joan of Arc chapter maps for toroidal-wrap boundary entries.

Background:
    The engine creates west-east passages via _create_we_passage:
        col = cx + 1
        if col == self.nb_columns:    # cx == nb_columns - 1 (0-based grid)
            col = 0; is_a_portal = True
    A 1-based ``(N, row)`` parses to 0-based ``(N-1, row)``, which trips
    the portal branch and creates a wrap passage to col 0. Same for sn.
"""
import re
from pathlib import Path


def token_to_0based(tok: str, nb_columns: int) -> tuple[int, int]:
    """Parse a path token ('a1', 'b1', 'f4' …) into 0-based (col, row)."""
    m = re.match(r"^([a-z]+)([0-9]+)$", tok)
    if not m:
        raise ValueError(f"unrecognised token: {tok!r}")
    letters, digits = m.group(1), m.group(2)
    col = 0
    for ch in letters:
        col = col * 26 + (ord(ch) - ord("a") + 1)
    col -= 1  # 1-based -> 0-based
    row = int(digits) - 1
    return col, row


def audit(path: Path) -> None:
    text = path.read_text(encoding="utf-8")
    nb_cols = nb_lines = None
    we: list[tuple[int, int]] = []  # 0-based
    sn: list[tuple[int, int]] = []  # 0-based
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith(";"):
            continue
        if line.startswith("nb_columns "):
            nb_cols = int(line.split()[1])
        elif line.startswith("nb_lines "):
            nb_lines = int(line.split()[1])
        elif line.startswith("west_east_paths "):
            for tok in line.split()[1:]:
                col, row = token_to_0based(tok, nb_cols or 0)
                we.append((col, row))
        elif line.startswith("south_north_paths "):
            for tok in line.split()[1:]:
                col, row = token_to_0based(tok, nb_cols or 0)
                sn.append((col, row))
    print(f"=== {path.name} (nb_columns={nb_cols}, nb_lines={nb_lines}) ===")
    # Wrap trigger in _create_we_passage:
    #   col = cx + 1
    #   if col == self.nb_columns:    # cx == nb_columns - 1 (0-based)
    # Wrap trigger in _create_sn_passage:
    #   line = cy + 1
    #   if line == self.nb_lines:     # cy == nb_lines - 1 (0-based)
    # So the **only** boundary tokens that wrap are:
    #   west_east: 0-based col == nb_columns - 1
    #   south_north: 0-based row == nb_lines - 1
    bad_we = [(c, r) for c, r in we if c == (nb_cols - 1)]
    bad_sn = [(c, r) for c, r in sn if r == (nb_lines - 1)]
    print(f"  we total={len(we)}, WRAP entries (1-based x == nb_columns): {bad_we}")
    print(f"  sn total={len(sn)}, WRAP entries (1-based y == nb_lines): {bad_sn}")
    we_cols = sorted({c for c, _ in we})
    sn_rows = sorted({r for _, r in sn})
    print(f"  we col range: {min(we_cols) if we_cols else '-'}..{max(we_cols) if we_cols else '-'}")
    print(f"  sn row range: {min(sn_rows) if sn_rows else '-'}..{max(sn_rows) if sn_rows else '-'}")
    print()


def main() -> None:
    base = Path("mods/aoe2/single/Joan of Arc")
    for f in sorted(base.glob("*.txt")):
        if f.name in ("campaign.txt", "rules.txt"):
            continue
        audit(f)


if __name__ == "__main__":
    main()
