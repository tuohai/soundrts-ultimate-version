"""Port canonical SoundRTS multiplayer maps to the 5 classic-RTS total conversions.

The topology (paths, bridges, terrain, high grounds, water, meadow placements,
player starts) is taken directly from ``res/multi`` so these are genuine
skirmish maps rather than miniature task-test strips.
Only the economy lines are converted to each mod's native deposits and its
starting units/resources.

Map title IDs 960001..960096 (intros 960101..960196) are allocated per mod.
These MUST stay clear of the core UI namespace (0..7815 in res/ui), which owns
main-menu strings such as 4031 single-player / 4033 multiplayer / 4041 quit.
The earlier 4001..4196 allocation overwrote those core strings in every
locale, so the main menu read map filenames instead of menu labels.
"""
from __future__ import annotations

import glob
import os
import re

MODS = ("starcraft1", "starcraft2", "warcraft1", "warcraft2", "warcraft3")
LOCALES = (
    "ui", "ui-be", "ui-cs", "ui-de", "ui-es", "ui-fr", "ui-it",
    "ui-pl", "ui-pt-BR", "ui-ru", "ui-sk", "ui-vi", "ui-zh",
)

# All 96 canonical skirmish maps in res/multi (excluding building_land_test.txt).
SOURCE_NAMES = sorted(
    x for x in os.listdir(os.path.join("res", "multi"))
    if x.endswith(".txt") and x != "building_land_test.txt"
)

ECON = {
    "starcraft1": {
        "goldmine": ("mineral_field", 1.0),
        "woods": ("mineral_field", 0.7),
        "stone_mines": ("geyser", 0.35),
        "orchard": ("geyser", 0.25),
        "shore_fish": ("mineral_field", 0.8),
        "deep_fish": ("mineral_field", 1.2),
        "units": "townhall 1 peasant 6",
        "resources": "200 100",
        "pop": 200,
        "land": "build_site",
    },
    "starcraft2": {
        "goldmine": ("mineral_field", 1.2),
        "woods": ("mineral_field", 0.85),
        "stone_mines": ("geyser", 0.45),
        "orchard": ("geyser", 0.32),
        "shore_fish": ("mineral_field", 1.0),
        "deep_fish": ("mineral_field", 1.5),
        "units": "townhall 1 peasant 7",
        "resources": "250 100",
        "pop": 200,
        "land": "build_site",
    },
    "warcraft1": {
        "goldmine": ("gold_mine", 1.0),
        "woods": ("forest", 1.0),
        "stone_mines": ("gold_mine", 0.35),
        "orchard": ("forest", 0.45),
        "shore_fish": ("gold_mine", 0.7),
        "deep_fish": ("gold_mine", 1.1),
        "units": "townhall 1 peasant 5",
        "resources": "250 100",
        "pop": 100,
        "land": "meadow",
    },
    "warcraft2": {
        "goldmine": ("gold_mine", 1.0),
        "woods": ("forest", 1.0),
        "stone_mines": ("oil_patch", 0.5),
        "orchard": ("oil_patch", 0.4),
        "shore_fish": ("oil_patch", 0.6),
        "deep_fish": ("oil_patch", 0.9),
        "units": "townhall 1 peasant 6",
        "resources": "300 150 0",
        "pop": 100,
        "land": "meadow",
    },
    "warcraft3": {
        "goldmine": ("gold_mine", 1.0),
        "woods": ("forest", 1.0),
        "stone_mines": ("gold_mine", 0.35),
        "orchard": ("forest", 0.45),
        "shore_fish": ("gold_mine", 0.8),
        "deep_fish": ("gold_mine", 1.2),
        "units": "townhall 1 peasant 5",
        "resources": "500 150",
        "pop": 100,
        "land": "meadow",
    },
}

GOLD_KEYS = {"goldmines", "goldmine"}
WOOD_KEYS = {"woods", "wood"}
STONE_KEYS = {"stone_mines", "stone_mine"}
ORCHARD_KEYS = {"orchard", "orchards"}
FISH_KEYS = {"shore_fish", "deep_fish"}

DEPOSIT_QTY = re.compile(r"^[0-9]+$")

# Legacy comma-separated coordinate start lines (e.g. "2,1 2,4") are not
# understood by the current World parser; convert to letter coordinates.
COORD = re.compile(r"^(\d+),(\d+)$")


def coord_to_alpha(x: int, y: int) -> str:
    letters = ""
    n = int(x)
    while n > 0:
        n, r = divmod(n - 1, 26)
        letters = chr(65 + r) + letters
    return f"{letters.lower()}{int(y)}"


def normalize_starting_squares(stripped: str) -> str | None:
    tokens = stripped.split()
    if len(tokens) < 2:
        return None
    out = []
    changed = False
    for t in tokens[1:]:
        m = COORD.match(t)
        if m:
            out.append(coord_to_alpha(int(m.group(1)), int(m.group(2))))
            changed = True
        else:
            out.append(t)
    return "starting_squares " + " ".join(out) if changed else None


def load_source(name: str) -> list[str]:
    path = os.path.join("res", "multi", name)
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read().splitlines()


def _convert_deposit_line(stripped: str, new_type: str, factor: float) -> str | None:
    tokens = stripped.split()
    if len(tokens) < 3 or not DEPOSIT_QTY.match(tokens[1]):
        return None
    try:
        qty = max(50, int(round(int(tokens[1]) * factor / 25.0) * 25))
    except ValueError:
        return None
    return f"{new_type} {qty} " + " ".join(tokens[2:])


def port_map(source_name: str, title_id: int, mod: str) -> str:
    econ = ECON[mod]
    src = load_source(source_name)
    out: list[str] = []
    starts: list[str] = []
    for raw in src:
        code = raw.split(";", 1)[0].rstrip()
        stripped = code.strip()
        tokens = stripped.split()
        if not tokens:
            out.append("")
            continue
        key = tokens[0]
        if key in ("title", "objective", "intro", "cut_scene"):
            continue
        if key in ("starting_units", "starting_resources", "global_population_limit",
                   "building_land", "nb_build_site_by_square", "nb_meadow_by_square",
                   "additional_build_sites", "map_music", "map_battle_music",
                   "map_victory_sound", "map_defeat_sound", "computer_only"):
            continue
        # pm1..pm3 define scripted scenario armies with base-mod unit names;
        # translate their starting squares instead so no undefined units appear
        # and nb_players_max is satisfied.
        if key == "player":
            if source_name in ("pm1.txt", "pm2.txt", "pm3.txt"):
                for tok in tokens[3:7]:
                    if re.match(r"^[a-z]+\d+$", tok) and tok not in starts:
                        starts.append(tok)
                        break
            continue
        group = None
        if key in GOLD_KEYS:
            group = "goldmine"
        elif key in WOOD_KEYS:
            group = "woods"
        elif key in STONE_KEYS:
            group = "stone_mines"
        elif key in ORCHARD_KEYS:
            group = "orchard"
        elif key in FISH_KEYS:
            group = key
        if group is not None:
            new_type, factor = econ[group]
            converted = _convert_deposit_line(stripped, new_type, factor)
            if converted:
                out.append(converted)
            continue
        if key == "starting_squares":
            fixed = normalize_starting_squares(stripped)
            if fixed:
                out.append(fixed)
                continue
        # pra8 is intentionally toroidal in res/multi; strip bottom-row
        # south_north entries so the ported copies stay non-toroidal and pass
        # the repository-wide wrap audit.
        if source_name == "pra8.txt" and key == "south_north_paths":
            filtered = [t for t in tokens[1:] if t not in ("h16", "i16")]
            if len(filtered) != len(tokens[1:]):
                if filtered:
                    out.append("south_north_paths " + " ".join(filtered))
                continue
        out.append(code)

    header = [
        f"; {source_name[:-4]} — {mod} multiplayer skirmish map",
        f"; Ported from res/multi/{source_name} topology with {mod} economy.",
        f"title {title_id}",
        "",
        f"building_land {econ['land']}",
        f"starting_units {econ['units']}",
        f"starting_resources {econ['resources']}",
        f"global_population_limit {econ['pop']}",
        "",
    ]
    if starts:
        header.append("starting_squares " + " ".join(starts))
        header.append("")
    insert_at = 0
    for i, l in enumerate(out):
        if l.strip() and not l.strip().startswith(";"):
            insert_at = i
            break
    body = out[:insert_at] + [""] + header + out[insert_at:]
    return "\n".join(body).rstrip() + "\n"


def write_tts() -> None:
    n = len(SOURCE_NAMES)
    for mod in MODS:
        for locale in LOCALES:
            path = os.path.join("mods", mod, locale, "tts.txt")
            with open(path, encoding="utf-8") as f:
                lines = f.read().splitlines()
            keep = []
            for l in lines:
                q = l.strip().split(None, 1)
                if q and q[0].isdigit() and (
                    4000 <= int(q[0]) < 4200 or 960000 <= int(q[0]) < 960300
                ):
                    continue
                if l.strip() in ("; Dedicated mod maps", "; Multiplayer map names"):
                    continue
                keep.append(l)
            while len(keep) >= 2 and not keep[-1].strip() and not keep[-2].strip():
                keep.pop()
            keep.append("")
            keep.append("; Multiplayer map names")
            for i, src in enumerate(SOURCE_NAMES):
                name = src[:-4]
                if locale == "ui-zh":
                    intro = f"在{name}进行对战。"
                elif locale == "ui":
                    intro = f"Skirmish on {name}."
                else:
                    intro = f"{name} ({locale})"
                keep.append(f"{960001 + i} {name}")
                keep.append(f"{960101 + i} {intro}")
            with open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write("\n".join(keep) + "\n")
        print("updated tts", mod, n)


def main() -> None:
    for mod in MODS:
        out_dir = os.path.join("mods", mod, "multi")
        os.makedirs(out_dir, exist_ok=True)
        for i, src in enumerate(SOURCE_NAMES):
            text = port_map(src, 960001 + i, mod)
            with open(os.path.join(out_dir, src), "w", encoding="utf-8", newline="\n") as f:
                f.write(text)
        print("ported maps", mod, len(SOURCE_NAMES))
    write_tts()


if __name__ == "__main__":
    main()
