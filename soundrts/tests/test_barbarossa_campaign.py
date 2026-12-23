"""Smoke tests for the Barbarossa campaign added in Phase 5."""
from pathlib import Path

BASE = Path("mods/aoe2/single/Barbarossa")
PLACE_TTS_IDS = (9560, 9561, 9562, 9563, 9564, 9565)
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
    assert "title 9500" in text
    assert "synopsis 9501" in text
    assert "default_faction teutons" in text
    assert "coop_campaign 1" in text
    assert "coop_missions 1 2 3 4 5 6" in text


def test_campaign_loads_from_aoe2_mod():
    from soundrts.lib.resource import res

    res.set_mods("aoe2")
    barbarossa = [c for c in res.campaigns() if c.name == "Barbarossa"][0]
    assert [ch.number for ch in barbarossa.chapters] == [0, 1, 2, 3, 4, 5, 6]
    assert barbarossa.title == ["9500"]
    assert barbarossa.supports_coop()
    assert set(barbarossa.coop_missions) == {1, 2, 3, 4, 5, 6}


def test_every_mission_has_progressive_objectives_and_outcomes():
    for n in range(1, 7):
        text = (BASE / f"{n}.txt").read_text(encoding="utf-8")
        assert _trigger(text, "register_objective"), f"ch{n} needs objective registration"
        assert _trigger(text, "add_objective"), f"ch{n} needs displayed objectives"
        assert _trigger(text, "victory"), f"ch{n} needs victory"
        assert _trigger(text, "defeat"), f"ch{n} needs defeat"
        assert _trigger(text, "(alliance 1)"), f"ch{n} needs player alliance"
        assert _trigger(text, "(alliance 2)"), f"ch{n} needs enemy alliance"


def test_first_crown_objective_does_not_complete_at_startup():
    text = (BASE / "1.txt").read_text(encoding="utf-8")
    assert not any(
        "objective_complete 2" in line and "victory" not in line
        for line in text.splitlines()
    )
    assert _trigger(text, "(do (objective_complete 2) (victory))")


def test_starting_story_units_do_not_auto_complete_objectives():
    for chapter, npc in ((1, "npc_barbarossa"), (6, "npc_emperor_body")):
        text = (BASE / f"{chapter}.txt").read_text(encoding="utf-8")
        assert not any(
            f"(has {npc})" in line and "objective_complete" in line
            for line in text.splitlines()
        )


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
    ids = (9500, 9501, 9502, 9503)
    ids += tuple(range(9510, 9516)) + tuple(range(9520, 9526))
    ids += tuple(range(9530, 9556)) + tuple(range(9560, 9566))
    ids += tuple(range(9570, 9578)) + tuple(range(9590, 9596))
    for locale in LOCALES:
        text = (BASE / locale / "tts.txt").read_text(encoding="utf-8")
        present = {int(line.split(None, 1)[0]) for line in text.splitlines()
                   if line[:1].isdigit() and len(line.split(None, 1)) == 2}
        missing = sorted(set(ids) - present)
        assert not missing, f"{locale} missing TTS ids: {missing}"


def test_story_npcs_have_rules_and_titles():
    rules = (BASE / "rules.txt").read_text(encoding="utf-8")
    style = (BASE / "ui" / "style.txt").read_text(encoding="utf-8")
    for name, title in (("npc_barbarossa", 9590), ("npc_henry", 9591),
                        ("npc_antipope", 9592), ("npc_envoy", 9593),
                        ("npc_frederick_son", 9594), ("npc_emperor_body", 9590)):
        assert f"def {name}" in rules
        assert f"title {title}" in style


def test_story_npcs_do_not_aggro():
    rules = (BASE / "rules.txt").read_text(encoding="utf-8")
    assert rules.count("agro_on_sight 0") >= 6
    assert rules.count("counterattack_enabled 0") >= 6
