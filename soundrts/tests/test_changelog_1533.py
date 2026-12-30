# -*- coding: utf-8 -*-
"""审计：1.5.3.3 — 五个经典 RTS 模组合成音效、星际气矿/魔兽2石油、魔兽3英雄经验与复活修复。

1.5.3.3 发布的内容是：
  * 新增：五模组合成 ``.ogg`` 音效全部接入 ``ui/style.txt``（含移动、采集、交资源），
    此前孤悬的 54 个文件已绑定；
  * 修复：星际 1/2 地图必含高能瓦斯；魔兽 2 ``oil_rig`` 真正产油
    （``is_an_extractor 1`` / ``is_gather 1`` / ``auto_production 1``）；
  * 修复：魔兽 3 九名英雄在正常对局可升级（44 单位按造价补 ``xp_reward``）
    且统一 ``revival_cost 150 50``，``increase_xp`` 改循环连升。

这些测试断言五种语言的发行说明都如实记录了上述内容，并且引擎/规则确实如此。
"""

from __future__ import annotations

from pathlib import Path

from soundrts.version import VERSION

_LANGS = ("zh", "en", "es", "it", "pt-BR")

# 每个条目都必须在五种语言的 1.5.3.3 段落里被点名（代码名、文件名、数字五语一致）。
_TOPICS = (
    "mods/starcraft1/ui/",
    "mods/starcraft2/ui/",
    "mods/warcraft1/ui/",
    "mods/warcraft2/ui/",
    "mods/warcraft3/ui/",
    "tools/gen_classic_rts_sfx.py",
    "soundrts/tests/test_classic_rts_mods.py",
    "oil_patch",
    "oil_rig",
    "is_an_extractor 1",
    "is_gather 1",
    "auto_production 1",
    "production_type resource3",
    "mods/warcraft2/rules.txt",
    "paladin",
    "keeper_of_the_grove",
    "xp_thresholds",
    "xp_reward",
    "xp_reward 0",
    "revival_cost 100000 0",
    "revival_cost 150 50",
    "revival_time 40",
    "600",
    "mods/warcraft3/rules.txt",
    "soundrts/worldunit/world_status_update.py",
    "increase_xp",
    "level_up_reset_xp",
    "soundrts/tests/test_changelog_1533.py",
)


def _source(*path_parts):
    return (
        Path(__file__).resolve().parents[2].joinpath(*path_parts).read_text(encoding="utf-8")
    )


def _section(lang: str, version: str, next_version: str) -> str:
    text = _source("doc_src", "src", lang, "relnotes.rst")
    start = text.index("\n%s\n" % version)
    rest = text[start:]
    next_idx = rest.find("\n%s\n" % next_version)
    return rest if next_idx == -1 else rest[:next_idx]


def _section_1533(lang: str) -> str:
    return _section(lang, "1.5.3.3", "1.5.3.2")


def test_version_is_at_least_1533():
    """当前 VERSION 必须 >= 1.5.3.3。"""
    assert tuple(int(x) for x in VERSION.split(".")) >= (1, 5, 3, 3)


def test_all_relnotes_have_1533_before_1532_in_all_five_languages():
    """五种语言都必须有 1.5.3.3 段落，而且排在 1.5.3.2 之前。"""
    for lang in _LANGS:
        src = _source("doc_src", "src", lang, "relnotes.rst")
        assert "\n1.5.3.3\n" in src, (lang, "missing 1.5.3.3 header")
        assert src.index("\n1.5.3.3\n") < src.index("\n1.5.3.2\n"), (
            lang,
            "1.5.3.3 must come before 1.5.3.2",
        )


def test_all_relnotes_mention_every_1533_topic_in_all_five_languages():
    """五种语言的 1.5.3.3 段落都必须点名全部新内容。"""
    for lang in _LANGS:
        section = _section_1533(lang)
        for topic in _TOPICS:
            assert topic in section, (lang, topic)


def test_the_1533_topics_are_not_buried_in_the_1532_section():
    """1.5.3.2 段落不该提前提到 1.5.3.3 的专属内容。"""
    for lang in _LANGS:
        section = _section(lang, "1.5.3.2", "1.5.3.1")
        for topic in ("revival_cost 150 50", "test_changelog_1533.py"):
            assert topic not in section, (lang, topic)


def _wc3_rules():
    return _source("mods", "warcraft3", "rules.txt")


def test_wc3_every_unit_has_positive_xp_reward():
    """魔兽 3 全部 44 个 ``wc3_unit`` 单位都有正 ``xp_reward``，英雄为 150。"""
    import re

    text = _wc3_rules()
    checked = 0
    for block in re.findall(r"^def (\S+)\n(.*?)(?=^def |\Z)", text, re.M | re.S):
        name, body = block
        if "is_a wc3_unit" not in body or "class building" in body:
            continue
        m = re.search(r"^xp_reward (\d+)$", body, re.M)
        assert m, name
        value = int(m.group(1))
        assert value > 0, name
        if "xp_thresholds" in body:
            assert value == 150, name
        checked += 1
    assert checked == 44, checked


def test_wc3_all_heroes_share_sane_revival_cost():
    """九名英雄统一 ``revival_cost 150 50``，不再有 100000 的天价复活费。"""
    import re

    text = _wc3_rules()
    assert "revival_cost 100000" not in text
    heroes = [
        body
        for _name, body in re.findall(r"^def (\S+)\n(.*?)(?=^def |\Z)", text, re.M | re.S)
        if "xp_thresholds" in body
    ]
    assert len(heroes) == 9, len(heroes)
    for body in heroes:
        assert "is_revivable 1" in body
        assert "revival_cost 150 50" in body
        assert "revival_time 40" in body


def test_wc2_oil_rig_actually_produces():
    """魔兽 2 ``oil_rig`` 带齐萃取自动生产字段（回归断言）。"""
    import re

    text = _source("mods", "warcraft2", "rules.txt")
    m = re.search(r"^def oil_rig\n(.*?)(?=^def |\Z)", text, re.M | re.S)
    assert m, "oil_rig missing"
    body = m.group(1)
    for token in (
        "is_an_extractor 1",
        "is_gather 1",
        "auto_production 1",
        "production_type resource3",
        "requires_deposit oil_patch",
    ):
        assert token in body, token


def test_increase_xp_loops_over_multiple_levels():
    """``increase_xp`` 必须循环结算，一次大额经验可连升多级。"""
    import inspect

    from soundrts.worldunit.world_status_update import CreatureStatusUpdate

    src = inspect.getsource(CreatureStatusUpdate.increase_xp)
    assert "while" in src
    assert "level_up_reset_xp" in src
