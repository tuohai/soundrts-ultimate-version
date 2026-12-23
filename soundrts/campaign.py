import configparser
import os
import re
from pathlib import Path
import hashlib
import pygame

from . import msgparts as mp
from .clientmedia import play_sequence, voice
from .clientmenu import Menu
from .game import MissionGame
from .lib.package import resource_layer
from .lib.msgs import nb2msg
from .lib.resource import res
from .mapfile import Map
from .paths import CAMPAIGNS_CONFIG_PATH
from .lib import sound


def parse_chapter_spec(text: str) -> frozenset[int]:
    """Parse ``1 2 3``, ``1-29``, or ``1,2,3`` chapter lists from campaign.txt."""
    numbers: set[int] = set()
    for token in re.split(r"[\s,]+", text.strip()):
        if not token:
            continue
        if "-" in token:
            start_s, end_s = token.split("-", 1)
            start, end = int(start_s), int(end_s)
            if start > end:
                start, end = end, start
            numbers.update(range(start, end + 1))
        else:
            numbers.add(int(token))
    return frozenset(numbers)


class Chapter:
    campaign: "Campaign"
    number: int

    def _next(self):
        return self.campaign.next(self)


class MissionChapter(Chapter):
    def __init__(self, campaign, number, map_):
        self.campaign = campaign
        self.number = number
        self.map = map_

    @property
    def title(self):
        return self.map.title[1:]

    def _run_victory_menu(self):
        # 帝国时代决定版风格：通关后明确播报"下一关已解锁"。
        voice.important(mp.NEXT_MISSION_UNLOCKED)
        menu = Menu(menu_type="submenu")
        menu.append(mp.CONTINUE, self._next())
        menu.append(mp.QUIT, None)
        menu.run()

    def _run_defeat_menu(self):
        # 决定版风格：失败菜单提供"重新挑战本关"。
        menu = Menu(menu_type="submenu")
        menu.append(mp.RETRY_THIS_MISSION, self)
        menu.append(mp.QUIT, None)
        menu.run()

    def run(self):
        voice.important(self.title)
        game = MissionGame(self)
        # 共用 N.txt 的合作战役地图在磁盘上含合作向强化；单人加载时还原为基线布局。
        from .campaign_map_mode import map_for_solo_campaign

        game.map = map_for_solo_campaign(self.map)
        # 帝国时代决定版风格难度：把本战役选定的敌人强度百分比传给单人战役会话，
        # 由 game.run 写入世界，确定性地缩放敌方单位 hp/伤害（回放也会记录）。
        #
        # 难度等级名（"easy".."extreme"）同样要传：决定版的关卡内容随难度
        # 不同（例如《 El Cid》第四章在标准难度下阿方索的基地带城堡、玩家
        # 开局就带"近射孔"），地图脚本靠 ``(difficulty standard)`` 分支。
        try:
            hp, dmg = self.campaign.difficulty_factors()
            game.enemy_hp_factor = hp
            game.enemy_damage_factor = dmg
            game.coop_difficulty = self.campaign.get_difficulty()
            game.scenario_difficulty = game.coop_difficulty
        except Exception:
            pass
        game.run()
        self.run_next_step(game)

    def run_next_step(self, game):
        if game.has_victory():
            self.campaign.unlock_next(self)
            if self._next():
                self._run_victory_menu()
        else:
            self._run_defeat_menu()


class RandomMapMissionChapter(MissionChapter):
    """Campaign mission whose terrain is generated on each play."""

    def __init__(self, campaign, number, config, title, overlay):
        self.campaign = campaign
        self.number = number
        self._config = config
        self._title = title
        self._overlay = overlay
        self.map = None
        self.last_seed: int | None = None

    @property
    def title(self):
        return self._title

    def build_map(self):
        from .randommap import make_campaign_map

        self.map, self.last_seed = make_campaign_map(
            self._config,
            self._overlay,
            self.campaign.name,
            self.number,
        )
        return self.map

    def run(self):
        self.build_map()
        super().run()


def ensure_chapter_map(chapter: Chapter):
    """Return a ready ``Map`` for *chapter*, generating random-map chapters first."""
    if isinstance(chapter, RandomMapMissionChapter):
        return chapter.build_map()
    return chapter.map


def load_coop_chapter_map(campaign: "Campaign", chapter: Chapter):
    """Load the mission map for co-op (same ``N.txt`` as single-player)."""
    del campaign  # same chapter object; kept for call-site compatibility
    return ensure_chapter_map(chapter)


class CutSceneChapter(Chapter):
    def __init__(self, campaign, number, path):
        self.campaign = campaign
        self.number = number
        self.path = path
        self._load()

    def _load(self):
        with self.campaign.resources.open_text(self.path) as chapter_file:
            s = chapter_file.read()
        
        # 从文本中提取title部分
        m = re.search("title[ \t]+(.*?)$", s, re.MULTILINE)
        if m:
            title = m.group(1).strip()
            try:
                self.title = [int(title)] # 尝试作为数字处理
            except ValueError:
                self.title = [title]      # 作为文本处理
        else:
            self.title = []
            
        # 从文本中提取sequence部分
        m = re.search("sequence[ \t=]+(.*?)$", s, re.MULTILINE)
        
        if m:
            content = m.group(1).strip()
            
            # 只有当内容被双引号括起来时，才作为整体处理
            if (content.startswith('"') and content.endswith('"')):
                # 去掉引号，作为一个整体
                sequence = [content[1:-1]]
            else:
                # split() 而非 split(" ")：CRLF 会在末 token 上留下 \r，TTS 查不到 ID
                sequence = content.split()
                sequence = [int(x) if x.isdigit() else x for x in sequence]
                # 过滤掉可能的空字符串
                sequence = [item for item in sequence if item]
        else:
            sequence = []
        self.sequence = sequence

    def run(self):
        # 保存当前音乐状态
        current_music_id = sound.current_music
        music_was_playing = pygame.mixer.music.get_busy()
        
        # 完全停止背景音乐，确保过场剧情期间没有音乐播放
        if music_was_playing:
            sound.stop_music()
        
        # 菜单确认时已播过标题；勿用 important（任意键打断）。正文走 play_sequence。
        play_sequence(self.sequence)
        self.campaign.unlock_next(self)
        
        # 恢复背景音乐
        if music_was_playing and current_music_id:
            sound.play_music(current_music_id)
            
        if self._next():
            self._next().run()

    def run_for_coop(self):
        """Play this cutscene and advance co-op bookmark only (no auto-start next mission)."""
        current_music_id = sound.current_music
        music_was_playing = pygame.mixer.music.get_busy()

        if music_was_playing:
            sound.stop_music()

        # 勿用 important（任意键打断）；正文走 play_sequence。
        play_sequence(self.sequence)
        self.campaign.unlock_next_coop(self)

        if music_was_playing and current_music_id:
            sound.play_music(current_music_id)


class Campaign:
    def _id(self):
        # 生成一个唯一的ID，但保留可读性
        # 对于中文名称，使用name的哈希值作为ID的一部分
        if re.search(r'[^\x00-\x7F]', self.name):  # 检查是否包含非ASCII字符
            hash_part = hashlib.md5(self.name.encode('utf-8')).hexdigest()[:8]
            return f"campaign_{hash_part}"
        else:
            return re.sub("[^a-zA-Z0-9]", "_", self.name)

    def __init__(self, package, path):
        self.name = Path(path).stem
        self.resources = resource_layer(package, self.name)
        self._set_title_and_mods()
        self._set_mods_from_mods_txt()
        # Load campaign-local rules (e.g. joan_relic / npc_reims_cathedral)
        # so they are available when the map text parser checks rules.get(...).
        from .definitions import rules

        if self.resources.isfile("rules.txt"):
            with self.resources.open_text("rules.txt") as f:
                rules.read(f.read())
        self._set_chapters()

    def _set_title_and_mods(self):
        if self.resources.isfile("campaign.txt"):
            with self.resources.open_text("campaign.txt") as campaign_file:
                s = campaign_file.read()
        else:
            s = ""
        m = re.search("(?m)^title[ \t]+(.+)$", s)
        if m:
            self.title = m.group(1).split()
        else:
            self.title = [self.name]
        m = re.search("(?m)^mods[ \t]+(.+)$", s)
        if m:
            self.mods = m.group(1)
        elif re.search("(?m)^mods$", s):
            self.mods = ""
        else:
            self.mods = None
        # 可选战役简介（帝国时代决定版风格的 campaign synopsis）。
        # campaign.txt 里写 `synopsis <tts_id...>`，菜单据此朗读简介；未写则不显示。
        m = re.search("(?m)^synopsis[ \t]+(.+)$", s)
        if m:
            self.synopsis = [
                int(x) if x.isdigit() else x for x in m.group(1).split() if x
            ]
        else:
            self.synopsis = []
        m = re.search("(?m)^coop_campaign[ \t]+(.+)$", s)
        if m:
            self.coop_campaign = bool(int(m.group(1).strip()))
        else:
            self.coop_campaign = False
        m = re.search("(?m)^coop_intro[ \t]+(.+)$", s)
        if m:
            self.coop_intro = parse_chapter_spec(m.group(1))
        else:
            self.coop_intro = frozenset()
        m = re.search("(?m)^coop_missions[ \t]+(.+)$", s)
        if m:
            self.coop_missions = parse_chapter_spec(m.group(1))
        else:
            self.coop_missions = frozenset()
        self.hero_min_level = {}
        m = re.search("(?m)^hero_min_level[ \t]+(.+)$", s)
        if m:
            for token in m.group(1).split():
                if ":" not in token:
                    continue
                ch_s, lv_s = token.split(":", 1)
                try:
                    self.hero_min_level[int(ch_s)] = int(lv_s)
                except ValueError:
                    pass
        # Optional fixed faction for solo mission clients (avoids random_faction).
        # Example: ``default_faction britons`` in campaign.txt.
        m = re.search("(?m)^default_faction[ \t]+(.+)$", s)
        if m:
            self.default_faction = m.group(1).strip().split()[0]
        else:
            self.default_faction = None

    def _set_mods_from_mods_txt(self):
        if self.resources.isfile("mods.txt"):
            with self.resources.open_text("mods.txt") as mods_file:
                self.mods = mods_file.read()

    def _set_chapters(self):
        self.chapters = []
        number = 0
        while True:
            filename = f"{number}.txt"
            if not self.resources.isfile(filename):
                filename = f"{number}.zip"
                if not self.resources.isfile(filename):
                    break
            if self._is_a_cutscene(filename):
                c = CutSceneChapter(self, number, filename)
            elif self._is_a_random_map_chapter(filename):
                from .randommap import parse_campaign_random_chapter

                with self.resources.open_text(filename) as chapter_file:
                    text = chapter_file.read()
                config, title, overlay = parse_campaign_random_chapter(text)
                c = RandomMapMissionChapter(self, number, config, title, overlay)
            else:
                with self.resources.open_binary(filename) as chapter_file:
                    map_ = Map.load(chapter_file, filename)
                map_.name = self.name + "/" + str(number)
                c = MissionChapter(self, number, map_)
            self.chapters.append(c)
            number += 1

    def _is_a_cutscene(self, path):
        if not path.endswith(".txt"):
            return False
        with self.resources.open_text(path) as chapter_file:
            return chapter_file.readline().strip() == "cut_scene_chapter"

    def _is_a_random_map_chapter(self, path):
        if not path.endswith(".txt"):
            return False
        with self.resources.open_text(path) as chapter_file:
            return chapter_file.readline().strip() == "random_map_chapter"

    def chapter(self, number):
        if number < len(self.chapters):
            return self.chapters[number]
        else:
            return None

    def next(self, chapter):
        return self.chapter(chapter.number + 1)

    def _get_bookmark(self):
        """单人战役进度书签：指向"下一个可玩章节"在 ``self.chapters`` 中的下标。

        缺省为 0（全新战役）：序章 0.txt 尚未播放，第一个任务章节（下标 1）
        暂不可玩。
        """
        c = self._read_config()
        return c.getint(self._id(), "chapter", fallback=0)

    def _available_chapters(self):
        """已解锁的章节：下标 <= 书签（书签指向下一个可玩章节，故取不到它）。"""
        return self.chapters[: self._get_bookmark()]

    def _get_coop_bookmark(self):
        """合作战役进度书签（与单人 ``chapter`` 独立持久化）。"""
        c = self._read_config()
        return c.getint(self._id(), "coop_chapter", fallback=0)

    def _set_coop_bookmark(self, number):
        c = self._read_config()
        c.set(self._id(), "coop_chapter", repr(number))
        self._write_config(c)

    def _available_coop_chapters(self):
        """合作战役中已解锁的章节（书签指向"下一个可玩章节"）。"""
        bookmark = self._get_coop_bookmark()
        return [ch for ch in self.chapters if ch.number <= bookmark]

    def coop_mission_chapters(self):
        """Mission chapters playable in co-op (listed in ``coop_missions``)."""
        if not self.coop_missions:
            return []
        chapters = []
        for ch in self.chapters:
            if isinstance(ch, CutSceneChapter):
                continue
            if ch.number in self.coop_missions:
                chapters.append(ch)
        return chapters

    def coop_menu_chapters(self):
        """Chapters listed in the co-op campaign browser (intro cutscenes + co-op missions)."""
        if not self.supports_coop():
            return []
        mission_numbers = {ch.number for ch in self.coop_mission_chapters()}
        chapters = []
        for ch in self.chapters:
            if isinstance(ch, CutSceneChapter) and ch.number in self.coop_intro:
                chapters.append(ch)
            elif ch.number in mission_numbers:
                chapters.append(ch)
        return chapters

    def supports_coop(self) -> bool:
        return bool(self.coop_campaign)

    def _set_bookmark(self, number):
        c = self._read_config()
        c.set(self._id(), "chapter", repr(number))
        self._write_config(c)

    def _read_config(self):
        c = configparser.ConfigParser()
        if os.path.isfile(CAMPAIGNS_CONFIG_PATH):
            # 必须用 with：open() 返回的文件对象不会被 configparser 关闭，
            # 泄漏句柄（Windows 上很快耗尽），且 pytest 会把 ResourceWarning
            # 升级为错误。
            with open(CAMPAIGNS_CONFIG_PATH, encoding="utf-8") as f:
                c.read_file(f)
        if self._id() not in c.sections():
            c.add_section(self._id())
        return c

    def _write_config(self, c):
        with open(CAMPAIGNS_CONFIG_PATH, "w", encoding="utf-8") as f:
            c.write(f)

    def get_flags(self):
        c = self._read_config()
        raw = c.get(self._id(), "flags", fallback="")
        if not raw:
            return set()
        return {part.strip() for part in raw.split(",") if part.strip()}

    def has_flag(self, flag):
        return flag in self.get_flags()

    def set_flag(self, flag):
        flags = self.get_flags()
        if flag in flags:
            return
        flags.add(flag)
        c = self._read_config()
        c.set(self._id(), "flags", ",".join(sorted(flags)))
        self._write_config(c)

    def clear_flag(self, flag):
        flags = self.get_flags()
        if flag not in flags:
            return
        flags.discard(flag)
        c = self._read_config()
        if flags:
            c.set(self._id(), "flags", ",".join(sorted(flags)))
        else:
            c.set(self._id(), "flags", "")
        self._write_config(c)

    def get_difficulty(self):
        """返回本战役当前难度等级（持久化于战役配置；缺省为标准）。

        单人战役使用全部 5 档（简单/标准/中等/困难/极难）。决定版的
        "标准档礼物"通过语义档 ``story``（easy + standard）表达，见
        ``coop_difficulty.STORY_TIERS``。
        """
        from .coop_difficulty import normalize_single_player_level

        c = self._read_config()
        return normalize_single_player_level(c.get(self._id(), "difficulty", fallback=""))

    def set_difficulty(self, level):
        from .coop_difficulty import normalize_single_player_level

        c = self._read_config()
        c.set(self._id(), "difficulty", normalize_single_player_level(level))
        self._write_config(c)

    def difficulty_factors(self):
        """单人战役按当前难度返回 (enemy_hp%, enemy_damage%)（单人 → 不做人数缩放）。"""
        from .coop_difficulty import factors

        return factors(self.get_difficulty(), 1)

    def unlock_next(self, chapter):
        """推进单人战役书签，使其指向"下一个可玩章节"。

        书签语义（与 ``_available_chapters`` / ``menu()`` 一致）：
            章节下标 <  书签 -> 已完成
            章节下标 == 书签 -> 当前可玩
            章节下标 >  书签 -> 未解锁

        之前这里存的是"刚完成章节"的下标，于是刚打完的章节显示成
        "当前可玩"而不是"已完成"，而真正的下一关永远落在书签之后，
        变成"未解锁"——玩家无法继续推进战役。

        过场章节（CutSceneChapter，如 0.txt 序章）不占可玩位置，
        因此推进时跳过它们。
        """
        try:
            index = self.chapters.index(chapter)
        except ValueError:
            return
        for next_index in range(index + 1, len(self.chapters)):
            if isinstance(self.chapters[next_index], CutSceneChapter):
                continue
            self._set_bookmark(next_index)
            return
        # 没有后续关卡了：保持最后一个已完成章节的下一位。
        self._set_bookmark(len(self.chapters))

    def get_coop_difficulty(self):
        """返回合作战役当前难度（与单人 ``difficulty`` 独立；缺省为中等）。"""
        from .coop_difficulty import MODERATE, normalize_level

        c = self._read_config()
        if c.has_option(self._id(), "coop_difficulty"):
            return normalize_level(c.get(self._id(), "coop_difficulty"))
        return MODERATE

    def set_coop_difficulty(self, level):
        from .coop_difficulty import normalize_level

        c = self._read_config()
        c.set(self._id(), "coop_difficulty", normalize_level(level))
        self._write_config(c)

    def _is_coop_menu_chapter(self, chapter) -> bool:
        """该章节是否会出现在合作战役菜单里（序章白名单或精选任务）。

        没有显式精选列表（``coop_intro`` / ``coop_missions`` 皆空）时退回旧行为：
        所有任务章节都可玩，过场章节不出现在菜单里。
        """
        if not getattr(self, "coop_missions", None) and not getattr(self, "coop_intro", None):
            return not isinstance(chapter, CutSceneChapter)
        mission_numbers = {ch.number for ch in self.coop_mission_chapters()}
        if isinstance(chapter, CutSceneChapter):
            return chapter.number in self.coop_intro
        return chapter.number in mission_numbers

    def unlock_next_coop(self, chapter):
        # 合作战役进度：记录"下一个可玩章节"的编号（章节号，不是列表下标）。
        #
        # 合作战役菜单按 chapter.number 比较书签：
        #     ch.number <  bookmark -> 已完成
        #     ch.number == bookmark -> 当前可玩
        #     ch.number >  bookmark -> 未解锁
        # 所以书签必须指向"下一个该打的章节"。之前这里存的是刚完成章节的
        # 列表下标，于是播完序章（number 0）后书签仍是 0，第一个合作关卡
        # 永远显示为"未解锁"，玩家无法开始。
        #
        # 精选合作章节允许不连续（例如只开放 1、3、5 关）：推进时必须跳到
        # 下一个真正列入合作菜单的章节，否则书签停在一个不在菜单里的编号上，
        # 后续章节会永远锁死。
        try:
            index = self.chapters.index(chapter)
        except ValueError:
            return
        for next_chapter in self.chapters[index + 1:]:
            if not self._is_coop_menu_chapter(next_chapter):
                continue
            self._set_coop_bookmark(next_chapter.number)
            return
        # 没有后续章节了：保持最后一个已完成章节的编号。
        self._set_coop_bookmark(chapter.number)

    def run(self):
        if self.mods is not None:
            res.set_mods(self.mods)
        try:
            res.set_campaign(self)

            # 重置战斗状态，并播放战役菜单音乐
            sound.in_battle = False
            sound.play_campaign_music()

            self.menu().run()
        finally:
            res.set_campaign()
            # 在返回主菜单时重置战斗状态并恢复播放主菜单音乐
            sound.in_battle = False
            sound.play_menu_music()

    def menu(self):
        # 帝国时代决定版风格的战役/任务浏览器：
        #  - 顶部可选"战役简介"（若 campaign.txt 提供 synopsis）；
        #  - "难度"项显示当前难度并可修改（持久化）；
        #  - 章节列表标注 已完成 / 未解锁，未解锁章节不可选（避免剧透标题）。
        from .coop_difficulty import label as _difficulty_label

        menu = Menu(self.title, menu_type="submenu")
        if self.synopsis:
            menu.append(mp.CAMPAIGN_SYNOPSIS, (self._play_synopsis, None))
        menu.append(
            mp.DIFFICULTY + _difficulty_label(self.get_difficulty()),
            (self._difficulty_menu, None),
        )
        bookmark = self._get_bookmark()
        # 书签指向"下一个可玩章节"的下标：
        #     下标 <  书签 -> 已完成
        #     下标 == 书签 -> 当前可玩
        #     下标 >  书签 -> 未解锁
        continue_target = None
        if bookmark < len(self.chapters):
            candidate = self.chapters[bookmark]
            if not isinstance(candidate, CutSceneChapter):
                continue_target = candidate
        if continue_target is not None:
            menu.append(mp.CONTINUE + continue_target.title, continue_target)
        for chapter in self.chapters:
            ch_idx = self.chapters.index(chapter)
            prefix = nb2msg(chapter.number) if chapter.number > 0 else []
            if isinstance(chapter, CutSceneChapter):
                # 过场章节（如 0.txt 序章）：在章节列表中显示，但只能播放。
                # 它不属于"可玩任务"，因此不占用书签位置，也不会被标记
                # 为"已完成"/"未解锁"——只是提供入口让玩家能看序章。
                if ch_idx < bookmark:
                    menu.append(prefix + chapter.title + mp.MISSION_COMPLETED, chapter)
                else:
                    menu.append(prefix + chapter.title, chapter)
                continue
            if ch_idx < bookmark:
                # 已通关：标注"已完成"，仍可重玩
                menu.append(prefix + chapter.title + mp.MISSION_COMPLETED, chapter)
            elif ch_idx == bookmark:
                # 当前可玩章节
                menu.append(prefix + chapter.title, chapter)
            else:
                # 未解锁：仅显示编号 + "未解锁"，不可选，避免剧透标题
                menu.append(prefix + mp.MISSION_LOCKED, None)
        menu.append(mp.BACK, None)
        return menu

    def _reopen_menu(self, _ignored=None):
        """重新展示战役菜单（用于在子操作后回到列表）。"""
        self.menu().run()

    def _play_synopsis(self, _ignored=None):
        if self.synopsis:
            # pygame 字幕；Enter 下一条，Esc 跳过（勿用 important：任意键都会打断）
            play_sequence(self.synopsis)
        self._reopen_menu()

    def _difficulty_menu(self, _ignored=None):
        # 单人战役有全部 5 档难度（简单/标准/中等/困难/极难），与合作战役
        # 一致。决定版的"标准档礼物"由语义档 story（easy + standard）表达，
        # 不需要为此砍掉"简单"或"极难"。
        from .coop_difficulty import LEVELS, label as _difficulty_label

        current = self.get_difficulty()
        entries = []
        default_idx = 1
        for i, lvl in enumerate(LEVELS):
            if lvl == current:
                default_idx = i
            entries.append((_difficulty_label(lvl), (self._choose_difficulty, lvl)))
        entries.append((mp.BACK, (self._reopen_menu, None)))
        Menu(
            mp.DIFFICULTY,
            entries,
            default_choice_index=default_idx,
            menu_type="submenu",
        ).run()

    def _choose_difficulty(self, level):
        self.set_difficulty(level)
        self._reopen_menu()
