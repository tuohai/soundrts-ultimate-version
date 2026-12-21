# -*- coding: utf-8 -*-
"""aoe2 AI must name real mod unit types after rules ``clear``."""
from __future__ import annotations

from pathlib import Path

from soundrts import definitions
from soundrts.definitions import Rules
from soundrts.worldplayerbase import base as player_base
from soundrts import worldplayercomputer as wpc


def _load_aoe2(monkeypatch):
    root = Path(__file__).resolve().parents[2]
    r = Rules()
    r.load(
        (root / "res" / "rules.txt").read_text(encoding="utf-8"),
        (root / "mods" / "aoe2" / "rules.txt").read_text(encoding="utf-8"),
    )
    monkeypatch.setattr(definitions, "rules", r)
    monkeypatch.setattr(player_base, "rules", r)
    monkeypatch.setattr(wpc, "rules", r)
    return r


def test_aoe2_clear_removes_base_aliases(monkeypatch):
    """Real DE trainables exist; base aliases are decay stubs for old maps."""
    r = _load_aoe2(monkeypatch)
    assert r.unit_class("militia") is not None
    assert r.unit_class("aoe_archer") is not None
    assert r.unit_class("aoe_knight") is not None
    assert r.unit_class("mangonel") is not None
    for name in ("archer", "knight", "footman", "catapult"):
        uc = r.unit_class(name)
        assert uc is not None, name
        assert getattr(uc, "decay", 0), name


def test_aoe2_ai_txt_has_no_mage():
    text = Path("mods/aoe2/ai.txt").read_text(encoding="utf-8")
    for line in text.splitlines():
        if line.lstrip().startswith(";"):
            continue
        assert " mage" not in f" {line} ", line


def test_aoe2_ai_txt_uses_real_units_and_unique_units():
    """AI plans must name aoe2 types (not footman/archer) and include castle UUs."""
    text = Path("mods/aoe2/ai.txt").read_text(encoding="utf-8")
    for line in text.splitlines():
        if not line.startswith("get "):
            continue
        for tok in line.split():
            assert tok not in ("footman", "archer", "knight", "catapult"), line
    for uu in (
        "longbowman",
        "throwing_axeman",
        "chu_ko_nu",
        "mangudai",
        "cataphract",
        "samurai",
        "teutonic_knight",
        "berserk",
        "rattan_archer",
        "organ_gun",
        "woad_raider",
        "jaguar_warrior",
        "gbeto",
    ):
        assert uu in text, uu
    assert "militia" in text and "aoe_archer" in text and "mangonel" in text
    assert "battering_ram" in text
    assert "portuguese_villager" in text and "chinese_villager" in text
    assert "aztec_villager" in text and "scout_cavalry" in text


def test_aoe2_ai_txt_dark_feudal_lines_have_no_castle_units():
    """First two get lines of each def are dark eco + feudal army only."""
    castle = {
        "aoe_knight",
        "mangonel",
        "battering_ram",
        "monk",
        "longbowman",
        "throwing_axeman",
        "chu_ko_nu",
        "mangudai",
        "cataphract",
        "samurai",
        "teutonic_knight",
        "berserk",
        "rattan_archer",
        "organ_gun",
        "jaguar_warrior",
        "woad_raider",
        "eagle_warrior",
        "cavalry_archer",
        "gbeto",
        "camel_rider",
    }
    n = 0
    for line in Path("mods/aoe2/ai.txt").read_text(encoding="utf-8").splitlines():
        if line.startswith("def "):
            n = 0
            continue
        if not line.startswith("get "):
            continue
        n += 1
        if n > 2:
            continue
        toks = set(line.split())
        assert not (toks & castle), line


def test_aoe2_ai_txt_asks_for_rams_after_feudal():
    """Castle/siege waves must request battering rams to crack town centers."""
    n = 0
    found_ram = False
    for line in Path("mods/aoe2/ai.txt").read_text(encoding="utf-8").splitlines():
        if line.startswith("def "):
            if n >= 3:
                assert found_ram
            n = 0
            found_ram = False
            continue
        if not line.startswith("get "):
            continue
        n += 1
        if n >= 3 and "battering_ram" in line.split():
            found_ram = True
    assert n < 3 or found_ram


_VIL = {
    "peasant",
    # dedicated villager units (one per civ); see mods/aoe2/rules.txt
    # NB: this list must grow as new civs are added. The 9 civs (britons,
    # byzantines, japanese, teutons, vikings, vietnamese, celts, malians,
    # saracens) all share the base `peasant` (aoe2-b style) and so are
    # covered by the "peasant" entry above.
    "armenian_villager",
    "aztec_villager",
    "berber_villager",
    "bulgarian_villager",
    "burgundian_villager",
    "burmese_villager",
    "chinese_villager",
    "ethiopian_villager",
    "georgian_villager",
    "incan_villager",
    "khmer_villager",
    "lithuanian_villager",
    "malay_villager",
    "mongol_herdsman",
    "portuguese_villager",
    "roman_villager",
    "sicilian_villager",
    "tartar_villager",
    # the 14 DLC civilisations (see _gen14.py)
    "bengali_villager",
    "dravidian_villager",
    "gurjara_villager",
    "jurchen_villager",
    "khitan_villager",
    "shu_villager",
    "wei_villager",
    "wu_villager",
    "mapuche_villager",
    "muisca_villager",
    "tupi_villager",
    "dane_villager",
    "saxon_villager",
    "varangian_villager",
}


def _ai_defs():
    text = Path("mods/aoe2/ai.txt").read_text(encoding="utf-8")
    current = None
    blocks = {}
    for line in text.splitlines():
        if line.startswith("def "):
            current = line.split()[1]
            blocks[current] = []
            continue
        if current is not None:
            blocks[current].append(line)
    return blocks


def _first_get_vil_target(lines):
    for line in lines:
        if not line.startswith("get "):
            continue
        toks = line.split()
        for i, tok in enumerate(toks[:-1]):
            if tok.isdigit() and toks[i + 1] in _VIL:
                return int(tok), toks[i + 1]
        return None
    return None


def test_aoe2_ai_txt_de_start_no_extra_vils_on_mid_tiers():
    """intermediate/advanced must not gift extra Dark Age villagers."""
    for name, lines in _ai_defs().items():
        if name.endswith("_intermediate") or name.endswith("_advanced"):
            assert not any(ln.startswith("starting_units ") for ln in lines), name


def test_aoe2_ai_txt_difficulty_adds_no_food():
    """AI gifts are gold/wood/food/stone; food (3rd number) stays 0 for every civ."""
    for name, lines in _ai_defs().items():
        for ln in lines:
            if ln.startswith("starting_resources "):
                parts = ln.split()
                assert len(parts) >= 5, name
                assert int(parts[3]) == 0, name


def test_aoe2_ai_txt_dark_vil_targets_above_de_start():
    """First get must still train after 3-vil (Chinese 6-vil) race start."""
    for name, lines in _ai_defs().items():
        got = _first_get_vil_target(lines)
        assert got is not None, name
        n, kind = got
        if name.startswith("chinese_"):
            assert kind == "chinese_villager" and n >= 12, name
        else:
            assert n >= 8, name


def test_aoe2_ai_txt_expert_nightmare_extra_vils_are_small():
    for name, lines in _ai_defs().items():
        extras = [ln for ln in lines if ln.startswith("starting_units ")]
        if name.endswith("_expert"):
            assert extras and extras[0].split()[1] == "1", name
        elif name.endswith("_nightmare"):
            assert extras and extras[0].split()[1] == "2", name
        elif name.endswith("_beginner"):
            assert not extras, name


def test_aoe2_expert_nightmare_jump_after_feudal():
    """Expert/nightmare branch on if_attacked / cavalry / archers; lower tiers do not."""
    for name, lines in _ai_defs().items():
        body = "\n".join(lines)
        if name.endswith("_expert") or name.endswith("_nightmare"):
            assert "if_attacked goto" in body, name
            assert "if_enemy cavalry goto" in body, name
            assert "if_enemy archer_unit goto" in body, name
            labels = {
                ln.split()[1]
                for ln in lines
                if ln.startswith("label ") and len(ln.split()) > 1
            }
            for ln in lines:
                if not ln.startswith("if_") and not ln.startswith("goto "):
                    continue
                toks = ln.split()
                if "goto" not in toks:
                    continue
                dest = toks[toks.index("goto") + 1]
                if dest.lstrip("-").isdigit():
                    continue
                assert dest in labels, "%s goto %s" % (name, dest)
        else:
            assert "if_attacked" not in body, name
            assert "if_enemy" not in body, name
