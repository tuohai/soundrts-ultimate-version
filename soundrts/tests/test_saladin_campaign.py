"""Smoke tests for the Saladin campaign added in Phase 5."""
from pathlib import Path

BASE = Path("mods/aoe2/single/Saladin")
PLACE_TTS_IDS = (9360, 9361, 9362, 9363, 9364, 9365)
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
    assert "title 9300" in text
    assert "synopsis 9301" in text
    assert "default_faction saracens" in text
    assert "coop_campaign 1" in text
    assert "coop_missions 1 2 3 4 5 6" in text


def test_campaign_loads_from_aoe2_mod():
    from soundrts.lib.resource import res

    res.set_mods("aoe2")
    saladin = [c for c in res.campaigns() if c.name == "Saladin"][0]
    assert [ch.number for ch in saladin.chapters] == [0, 1, 2, 3, 4, 5, 6]
    assert saladin.title == ["9300"]
    assert saladin.supports_coop()
    assert set(saladin.coop_missions) == {1, 2, 3, 4, 5, 6}


def test_every_mission_has_progressive_objectives_and_outcomes():
    for n in range(1, 7):
        text = (BASE / f"{n}.txt").read_text(encoding="utf-8")
        assert _trigger(text, "register_objective"), f"ch{n} needs objective registration"
        assert _trigger(text, "add_objective"), f"ch{n} needs displayed objectives"
        assert _trigger(text, "victory") or "register_objective 1 2" in text, f"ch{n} needs victory or two registered objectives"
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
    ids = (9300, 9301, 9302, 9303)
    ids += tuple(range(9310, 9316)) + tuple(range(9320, 9326))
    ids += tuple(range(9330, 9356)) + tuple(range(9360, 9366))
    ids += tuple(range(9370, 9378)) + tuple(range(9390, 9396))
    for locale in LOCALES:
        text = (BASE / locale / "tts.txt").read_text(encoding="utf-8")
        present = {int(line.split(None, 1)[0]) for line in text.splitlines()
                   if line[:1].isdigit() and len(line.split(None, 1)) == 2}
        missing = sorted(set(ids) - present)
        assert not missing, f"{locale} missing TTS ids: {missing}"


def test_npc_story_units_have_rules_and_titles():
    rules = (BASE / "rules.txt").read_text(encoding="utf-8")
    style = (BASE / "ui" / "style.txt").read_text(encoding="utf-8")
    for name, title in (("npc_saladin", 9390), ("npc_reynald", 9391),
                        ("npc_richard", 9392), ("npc_guy", 9393),
                        ("npc_norman", 9394), ("npc_caliph", 9395)):
        assert f"def {name}" in rules
        assert f"title {title}" in style


def test_story_npcs_do_not_aggro():
    rules = (BASE / "rules.txt").read_text(encoding="utf-8")
    assert rules.count("agro_on_sight 0") >= 6
    assert rules.count("counterattack_enabled 0") >= 6
