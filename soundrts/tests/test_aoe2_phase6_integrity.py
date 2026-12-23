"""Phase 6 integrity tests for the AoE2 mod's TTS and campaign resources."""
from __future__ import annotations

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
MOD = ROOT / "mods" / "aoe2"
SINGLE = MOD / "single"
CAMPAIGNS = (
    "Attila the Hun", "Barbarossa", "El Cid", "Genghis Khan",
    "Joan of Arc", "Montezuma", "Saladin", "William Wallace",
)
# ``title 80`` on ``wood`` is an old numeric label, not a TTS id.
LEGACY_NON_TTS_TITLES = {80}


def _parse_tts(path: Path) -> dict[int, str]:
    result: dict[int, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        match = re.match(r"^(\d+)\s+(\S.*)$", line)
        if match:
            result[int(match.group(1))] = match.group(2).strip()
    return result


def _style_title_ids() -> set[int]:
    ids = set()
    for line in (MOD / "ui" / "style.txt").read_text(encoding="utf-8").splitlines():
        match = re.match(r"^title\s+(\d+)\s*$", line)
        if match:
            ids.add(int(match.group(1)))
    return ids - LEGACY_NON_TTS_TITLES


def _style_title_map() -> dict[int, str]:
    """Map TTS ids to the English label of the style block that uses them."""
    mapping: dict[int, str] = {}
    block = None
    for line in (MOD / "ui" / "style.txt").read_text(encoding="utf-8").splitlines():
        if line.startswith("def "):
            block = line.split(None, 1)[1].strip()
            continue
        match = re.match(r"^title\s+(\d+)\s*$", line)
        if match and block and int(match.group(1)) not in LEGACY_NON_TTS_TITLES:
            mapping[int(match.group(1))] = block
    return mapping


def test_every_style_title_has_mod_tts_text():
    have = set(_parse_tts(MOD / "ui" / "tts.txt"))
    missing = sorted(_style_title_ids() - have)
    assert not missing, f"style titles missing TTS text: {missing}"


def test_localised_style_titles_use_the_english_text():
    """A style title id must announce the same thing in every language pack.

    This catches the DLC block where 11 locales were shifted by three ids,
    so ``def wootz_steel`` (title 9199) announced "Fortified Bastions".
    """
    english = _parse_tts(MOD / "ui" / "tts.txt")
    titles = _style_title_map()
    for path in sorted(MOD.glob("ui-*/tts.txt")):
        localized = _parse_tts(path)
        wrong = []
        for ident, name in titles.items():
            if ident not in localized:
                continue
            text = localized[ident].strip()
            if text != english[ident].strip() and ident in localized:
                # Locales may translate the announcement, but the exact
                # English DLC labels were copied verbatim into every pack.
                if ident >= 9132 and english[ident] in localized.values():
                    wrong.append((ident, name, text))
        assert not wrong, f"{path} has shifted DLC title text: {wrong[:5]}"


def test_mod_tts_has_no_duplicate_ids():
    counts: dict[int, int] = {}
    for line in (MOD / "ui" / "tts.txt").read_text(encoding="utf-8").splitlines():
        match = re.match(r"^(\d+)\s+", line)
        if match:
            ident = int(match.group(1))
            counts[ident] = counts.get(ident, 0) + 1
    duplicates = sorted(k for k, v in counts.items() if v > 1)
    assert not duplicates, f"duplicate TTS ids in mod ui/tts.txt: {duplicates}"


def test_localised_tts_has_no_duplicate_ids():
    for path in sorted(MOD.glob("ui-*/tts.txt")):
        counts: dict[int, int] = {}
        for line in path.read_text(encoding="utf-8").splitlines():
            match = re.match(r"^(\d+)\s+", line)
            if match:
                ident = int(match.group(1))
                counts[ident] = counts.get(ident, 0) + 1
        duplicates = sorted(k for k, v in counts.items() if v > 1)
        assert not duplicates, f"duplicate TTS ids in {path}: {duplicates}"


def test_mod_tts_does_not_shadow_engine_message_ids():
    """Mod TTS must not hijack engine command ids such as F9 (5544)."""
    reserved: set[int] = set()
    pattern = re.compile(r"^\s*[A-Z][A-Z0-9_]*\s*=\s*\[(\d+)\]", re.MULTILINE)
    for path in (ROOT / "soundrts").rglob("*.py"):
        for match in pattern.finditer(path.read_text(encoding="utf-8", errors="ignore")):
            reserved.add(int(match.group(1)))
    clash = set(_parse_tts(MOD / "ui" / "tts.txt")) & reserved
    assert not clash, f"mod TTS shadows engine message ids: {sorted(clash)}"


def test_campaign_tts_ranges_do_not_collide():
    ids: dict[str, set[int]] = {}
    for name in CAMPAIGNS:
        ids[name] = set(_parse_tts(SINGLE / name / "ui" / "tts.txt"))
    for i, first in enumerate(CAMPAIGNS):
        for second in CAMPAIGNS[i + 1:]:
            clash = sorted(ids[first] & ids[second])
            assert not clash, f"TTS id collision between {first} and {second}: {clash}"


def test_el_cid_does_not_overwrite_dlc_style_titles():
    dlc_ids = set(range(9132, 9221))
    campaign_ids = set(_parse_tts(SINGLE / "El Cid" / "ui" / "tts.txt"))
    assert not (dlc_ids & campaign_ids), (
        f"El Cid TTS ids collide with DLC style titles: {sorted(dlc_ids & campaign_ids)}"
    )


@pytest.mark.parametrize("locale", ("ui", "ui-zh"))
def test_saladin_core_and_chinese_tts_have_ending_ids(locale):
    ids = _parse_tts(SINGLE / "Saladin" / locale / "tts.txt")
    assert {9380, 9381} <= set(ids), (
        f"Saladin/{locale}/tts.txt is missing ending narration 9380/9381"
    )


def test_relic_has_global_tts_text():
    assert "relic" in _parse_tts(MOD / "ui" / "tts.txt").get(8640, ""), (
        "global AoE2 TTS must define relic (8640) for all campaigns"
    )


def test_global_tts_locales_cover_the_english_ids():
    english = set(_parse_tts(MOD / "ui" / "tts.txt"))
    for path in sorted(MOD.glob("ui-*/tts.txt")):
        localised = _parse_tts(path)
        missing = sorted(english - set(localised))
        assert not missing, f"{path} missing global TTS ids: {missing}"


@pytest.mark.parametrize("campaign", CAMPAIGNS)
def test_campaign_tts_does_not_collide_with_global_style_ids(campaign):
    ids = set(_parse_tts(SINGLE / campaign / "ui" / "tts.txt"))
    clash = sorted(ids & _style_title_ids())
    assert not clash, (
        f"{campaign} TTS ids collide with global AoE2 style titles: {clash}"
    )


@pytest.mark.parametrize("campaign", CAMPAIGNS)
def test_each_localised_tts_covers_its_english_ids(campaign):
    english = _parse_tts(SINGLE / campaign / "ui" / "tts.txt")
    for path in sorted((SINGLE / campaign).glob("ui-*/tts.txt")):
        localised = _parse_tts(path)
        missing = sorted(set(english) - set(localised))
        assert not missing, f"{path} missing ids: {missing}"
