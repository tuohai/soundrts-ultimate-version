"""Regression: numeric sound IDs and TTS text IDs must not overlap."""

from pathlib import Path


def test_number_sound_ids_have_no_tts_entries():
    """6000-6010.ogg are number sounds; tts.txt must not reuse their IDs."""
    repo = Path(__file__).resolve().parents[2]
    for tts in sorted((repo / "res").glob("ui*/tts.txt")):
        for line in tts.read_text(encoding="utf-8").splitlines():
            text = line.lstrip("\ufeff").strip()
            if not text or text.startswith((";", "//")):
                continue
            key = text.split(None, 1)[0]
            if key.isdigit() and 6000 <= int(key) <= 6010:
                raise AssertionError(f"{tts.relative_to(repo)}: conflicting TTS ID {key}")


def test_ranked_result_messages_use_non_conflicting_ids():
    import soundrts.msgparts as mp

    assert mp.WIN_NOT_COUNTED == [6025]
    assert mp.RANKED_LOSS_RECORDED == [6026]
    assert mp.RANKED_DRAW_RECORDED == [6027]
    assert all(not 6000 <= value <= 6010 for value in (
        *mp.WIN_NOT_COUNTED,
        *mp.RANKED_LOSS_RECORDED,
        *mp.RANKED_DRAW_RECORDED,
    ))
