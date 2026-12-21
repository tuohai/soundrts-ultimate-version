"""Smoke tests for the Attila the Hun campaign added in Phase 5."""
from pathlib import Path

BASE = Path("mods/aoe2/single/Attila the Hun")
PLACE_TTS_IDS = (9650, 9651, 9652, 9653, 9654, 9655)
LOCALES = ("ui", "ui-be", "ui-cs", "ui-de", "ui-es", "ui-fr", "ui-it",
           "ui-pl", "ui-pt-BR", "ui-ru", "ui-sk", "ui-vi", "ui-zh")


def _trigger(text: str, keyword: str) -> bool:
    return any(line.strip().startswith("trigger ") and keyword in line
               for line in text.splitlines())


def test_all_chapters_and_metadata_exist():
    assert (BASE / "campaign.txt").is_file()
    assert (BASE / "rules.txt").is_file()
    assert (BASE / "ui" / "style.txt").is_file()
    for n in range(7):
        assert (BASE / f"{n}.txt").is_file()


def test_campaign_metadata_is_coop():
    text = (BASE / "campaign.txt").read_text(encoding="utf-8")
    assert "title 9600" in text
    assert "synopsis 9601" in text
    assert "default_faction huns" in text
    assert "coop_campaign 1" in text
    assert "coop_missions 1 2 3 4 5 6" in text


def test_campaign_loads_from_aoe2_mod():
    from soundrts.lib.resource import res

    res.set_mods("aoe2")
    attila = [c for c in res.campaigns() if c.name == "Attila the Hun"][0]
    assert [ch.number for ch in attila.chapters] == [0, 1, 2, 3, 4, 5, 6]
    assert attila.title == ["9600"]
    assert attila.supports_coop()
    assert set(attila.coop_missions) == {1, 2, 3, 4, 5, 6}


def test_every_mission_has_progressive_objectives_and_outcomes():
    for n in range(1, 7):
        text = (BASE / f"{n}.txt").read_text(encoding="utf-8")
        assert _trigger(text, "register_objective"), f"ch{n} needs objective registration"
        assert _trigger(text, "add_objective"), f"ch{n} needs displayed objectives"
        assert _trigger(text, "victory"), f"ch{n} needs victory"
        assert _trigger(text, "defeat"), f"ch{n} needs defeat"
        assert _trigger(text, "(alliance 1)"), f"ch{n} needs player alliance"
        assert _trigger(text, "(alliance 2)"), f"ch{n} needs enemy alliance"


def test_two_player_co_op_slots_exist_in_every_mission():
    for n in range(1, 7):
        text = (BASE / f"{n}.txt").read_text(encoding="utf-8")
        assert text.count("\nplayer ") >= 2, f"ch{n} needs two allied human slots"


def test_every_mission_marks_key_places():
    for n in range(1, 7):
        text = (BASE / f"{n}.txt").read_text(encoding="utf-8")
        lines = [line for line in text.splitlines()
                 if line.startswith("square_name ")]
        assert lines, f"ch{n} needs square_name annotations"
        referenced = set()
        for line in lines:
            parts = line.split()[1:]
            assert parts[0].isdigit() and int(parts[0]) in PLACE_TTS_IDS, (
                f"ch{n}: square_name must use a campaign place TTS id: {line}"
            )
            referenced.add(int(parts[0]))
        assert referenced, f"ch{n} needs a key place name"

def test_tts_ids_are_present_in_all_locales():
    ids = (9600, 9601, 9602, 9603)
    ids += tuple(range(9610, 9616)) + tuple(range(9620, 9626))
    ids += tuple(range(9630, 9642)) + tuple(range(9650, 9656))
    ids += tuple(range(9660, 9668)) + tuple(range(9690, 9696))
    for locale in LOCALES:
        text = (BASE / locale / "tts.txt").read_text(encoding="utf-8")
        present = {int(line.split(None, 1)[0]) for line in text.splitlines()
                   if line[:1].isdigit() and len(line.split(None, 1)) == 2}
        missing = sorted(set(ids) - present)
        assert not missing, f"{locale} missing TTS ids: {missing}"


def test_story_npcs_have_rules_and_titles():
    rules = (BASE / "rules.txt").read_text(encoding="utf-8")
    style = (BASE / "ui" / "style.txt").read_text(encoding="utf-8")
    for name, title in (("npc_attila", 9690), ("npc_priscus", 9691),
                        ("npc_honoria", 9692), ("npc_aetius", 9693),
                        ("npc_theodoric", 9694), ("npc_romulus", 9695)):
        assert f"def {name}" in rules
        assert f"title {title}" in style


def test_story_npcs_do_not_aggro():
    rules = (BASE / "rules.txt").read_text(encoding="utf-8")
    assert rules.count("agro_on_sight 0") >= 6
    assert rules.count("counterattack_enabled 0") >= 6
