
模组制作指南
::::::::::::

.. contents::

mods
-----

游戏的规则和表现可以通过模组来更改。

模组是一个文件夹，其中可能包含 rules.txt、ai.txt、ui（及其本地化版本）。其目录树结构与 "res" 文件夹的结构相同。

模组存放在主文件夹的 "mods" 文件夹中，或用户文件夹的 "mods" 文件夹中。要激活某个模组，必须在 SoundRTS.ini 的 "mods =" 参数中引用它。
例如：mods = soundpack,mymod,my_other_mod

rules.txt 文件会对默认文件打补丁。例如，一个含有这两行的 rules.txt 文件："def peasant" 和 "decay 20"，会使任何农民在 20 秒后消失。

模组多语言（ui-xx）
>>>>>>>>>>>>>>>>>>>

模组目录结构与 ``res`` 相同，可在 ``ui/`` 旁增加本地化文件夹（``ui-zh``、``ui-fr``、``ui-de`` 等）。游戏按用户 ``language.txt`` / 选项菜单语言（或 ``cfg/language.txt`` 回退、系统语言）加载对应语言；未翻译的条目回退到 ``ui/tts.txt``。

推荐目录 （以 ``mods/mymod/`` 为例）::

    ui/style.txt          ; title 7000
    ui/tts.txt            ; 7000 Pig Farm
    ui-zh/tts.txt         ; 7000 猪圈
    ui-fr/tts.txt         ; 7000 Ferme à porcs
    mod.txt               ; 可选：依赖与菜单显示名（见下）

可翻译内容 （模组激活后生效）：

- 单位/建筑/派系名称：``style.txt`` 中的 ``title \<ID\>`` + 各语言 ``tts.txt`` 中同 ID 的文本
- 单位简介：``intro \<ID\>`` + ``tts.txt``
- 模组内地图/战役：地图 ``title``/``intro`` 用 TTS 编号；战役文件夹可用 ``campaign.txt`` 的 ``title`` （与 ``res/single`` 战役相同）
- 整句翻译：在 ``tts.txt`` 中用等号，例如 ``objective be to eliminate the enemy = 目标为消灭敌人``

模组菜单显示名 （选项 → 模组，自 1.4.2.4 起）：

在 ``mod.txt`` 中增加 ``title`` 行，写法与 ``campaign.txt`` 相同——可用 TTS 编号或空格分隔的文字::

    title 7100

在 ``ui/tts.txt`` 与各 ``ui-xx/tts.txt`` 中定义该编号，例如 ``7100 Orc Faction Mod`` / ``7100 兽人模组``。未设置 ``title`` 时仍朗读文件夹名。

若暂不改 ``mod.txt``，也可在全局 ``res/ui-zh/tts.txt`` （或专用翻译 mod 的 ``ui-zh/tts.txt``）用词组映射文件夹名，例如 ``crazyMod9beta10 = 疯狂模组``。

说明：``rules.txt`` / ``ai.txt`` 无多语言版本；地图/战役子目录内的 ``ui-xx/style.txt`` 可能不被加载，但同目录 ``ui-xx/tts.txt`` 会加载。音效包（无 ``rules.txt`` 的 mod）在 `` 选项 → 音效包`` 菜单中同样支持 ``mod.txt`` 的 ``title`` 与各语言 ``tts.txt``。

仓库示例：``mods/orc/`` （多语言 ``ui-xx/tts.txt``）、``mods/prismalab/ui-fr/`` （法语 ``style.txt`` + ``tts.txt``）。

clear
>>>>>

要替换 rules.txt 或 style.txt 而非对其打补丁，请在文件顶部使用 "clear" 命令。这对 ai.txt 无效，
而且本来也不需要，因为在 ai.txt 中 def 命令会重写该 AI 的定义。

is_a
>>>>

在 style.txt 中 "is_a" 是继承另一个定义全部属性的方式，
而在 rules.txt 中，"is_a" 还用于确保城堡或要塞能允许市政厅所允许的内容。

注意：style.txt 和 rules.txt 中的继承树无需一致。

the rules
----------

从 SoundRTS 1.1 起，游戏规则存储在一个名为 rules.txt 的文件中。

faction
>>>>>>>

每个阵营都在 rules.txt 中定义。例如::

	def orc_faction
	class faction

注意："orc_faction" 名称以 "_faction" 结尾只是为了避免名称冲突。只要名称唯一，这个 "_faction" 后缀并非强制。

选阵营时方向键只读 ``title``；有 ``intro`` 时按 **G** 打开简介子菜单，上下键逐句听（自 1.4.7.2）。

unit
>>>>

注意：单位也可以是建筑。

count_limit
============

SoundRTS 1.2 alpha 10 新增。

`count_limit <值>`

默认值为 0（无限制）。
当限制生效时，达到上限的单位类型将无法被训练、建造、召唤、扶起、复活或由触发器（add_unit）添加。
不过转化（conversion）不受影响。

mdg_projectile / rdg_projectile
=================================

SoundRTS 1.3.8.2 新增。SoundRTS 1.3.9.1 补充低击高限制。取代已废弃的 ``is_ballistic``。

``mdg_projectile 0|1``

``rdg_projectile 0|1``

默认值为 0。设为 1 时，对应攻击类型视为投射物：

- 单位位于高地时，攻击海拔较低的目标可获得额外射程（每 1 级高度差 +1 格射程）
- 非投射物单位不能从低处攻击高地上的 ground 目标，无论射程多远

迁移说明：原先使用 ``is_ballistic 1`` 的 mod 应改为 ``rdg_projectile 1`` (远程) 或 ``mdg_projectile 1`` (近战投射物，如投石)；两种攻击可分别配置。

远程投射物示例::

    def archer
    rdg 3
    rdg_range 4
    rdg_projectile 1

projectile_lead
================

单位远程投射物是否**预判/命中移动目标**的 0/1 开关（``int_properties``），默认 0。

- ``0``：远程投射物按开火瞬间的瞄准点结算；若落地时目标已离开该点则 miss
- ``1``：可预判/跟踪移动目标（帝国时代 2「弹道学」类效果）

**需要飞行速度才有意义**：远程须 ``rdg_projectile`` + ``rdg_projectile_speed``（**格/秒**，>0）。否则即时命中，移动 miss 判定不会触发。

字段是**速度**，不是「飞了多少秒」。例如写 ``7`` = 每秒 7 格；不要把期望命中秒数（如 0.57）填进该字段。

**不要在引擎里写死科技名。** 用科技加成打开该标记，例如::

    effect info 8510
    effect bonus projectile_lead 1
    effect_bonus_targets archer_unit -hand_cannoneer galley scouttower

单位仍需 ``can_use_tech`` 含该科技。属性界面不播报 ``projectile_lead`` 的 ``+1``；可读说明用 ``effect info <tts_id>``（见下方 *info*）。

与 ``rdg_projectile`` 不同：后者表示攻击是否按投射物规则（高地射程等）；``projectile_lead`` 只控制移动目标是否 miss。

projectile_speed / mdg_projectile_speed / rdg_projectile_speed
================================================================

分路投射物**飞行速度**（格/秒，PRECISION），默认 0。

- ``rdg_projectile_speed``：仅当 ``rdg_projectile 1`` 的**远程**攻击使用
- ``mdg_projectile_speed``：仅当 ``mdg_projectile 1`` 的**近战投射物**攻击使用
- ``projectile_speed``：已弃用共用名；加载时按投射物标志迁到对应分路

**不要**把「希望飞多久（秒）」写进这些字段——那是速度。引擎用 **距离 ÷ 速度** 推算到达时刻（远则久）；速度为 0 或该路不是投射物 → 即时命中。

同一单位可同时有 ``mdg`` 与 ``rdg``（甚至 range 相同）：只有带 ``*_projectile`` 的那一路会按速度飞行。

aoe2 约略对齐 DE（均为速度）：箭/塔 ``7``，投石车 ``3.5``，投石机 ``1.6``。

示例::

    def aoe_archer
    rdg_projectile 1
    rdg_projectile_speed 7

    def mangonel
    mdg_projectile 1
    mdg_projectile_speed 3.5

详见 `投射物预判与飞行速度 <projectile-lead.htm>`_。

is_teleportable
================

SoundRTS 1.2 alpha 9 新增。

``is_teleportable 1``

该单位（或建筑）会受到传送效果或召回效果的影响。

stealth：隐形、隐身、侦测与破隐
=================================

SoundRTS 1.5.1.8 新增。

SoundRTS 有两种隐藏单位的方式，也有两种发现它们的方式。

^ 隐藏单位
^^^^^^^^^^

- ``is_invisible 1`` —— 该单位对敌人隐形。在被侦测到之前，它不会出现在网格视图中，敌人 AI 也不会感知到它。默认值：0。
- ``is_cloakable 1`` —— 该单位*可以*被隐身。每个 tick 开始时，引擎会清除所有 ``is_cloakable`` 单位的隐身标记，因此隐身是临时的：只有隐身者留在附近时才生效。
- ``is_a_cloaker 1`` —— 该单位为 ``cloaking_range`` 半径内的友方 ``is_cloakable`` 单位提供隐身。
- ``cloaking_range <n>`` —— 隐身半径，以格为单位（PRECISION）。默认值：6。

^ 侦测单位
^^^^^^^^^^

- ``is_a_detector 1`` —— 该单位能侦测 ``detection_range`` 半径内隐形的敌方单位。
- ``detection_range <n>`` —— 侦测半径，以格为单位（PRECISION）。默认值：8.5。

被侦测到的单位此后会被敌方玩家一直记住，即使侦测者阵亡或离开，因此一个侦测者就能让该位置在整个游戏中保持可见。

^ 攻击破隐
^^^^^^^^^^^

SoundRTS 1.5.1.8 新增。

- ``reveal_stealth_on_attack 1`` —— 在隐形或隐身状态下发动攻击，会让该单位暴露 ``stealth_reveal_time`` 秒。默认值：0（保持隐身，即旧有行为）。
- ``stealth_reveal_time <n>`` —— 暴露持续时间，以秒为单位（PRECISION）。默认值：3。填 0 表示永久暴露。

暴露期间，该单位的行为与普通可见单位相同：会显示在网格视图中，敌人可以感知并攻击它，隐身者也无法再为它隐身。窗口结束后，单位会恢复到原本的隐身状态。在窗口期内再次攻击只会刷新计时，而不会叠加。

示例 —— 一个开火后暴露 3 秒的间谍::

    def spy
        is_invisible 1
        reveal_stealth_on_attack 1
        stealth_reveal_time 3

hp_regen
=========

SoundRTS 1.2 alpha 11 新增。

`hp_regen <生命值回复速率>`

例如，使用 "hp_regen 0.15" 时，该单位每秒回复 0.15 点生命值。

mana_start
===========

SoundRTS 1.2 alpha 10 新增。

``mana_start 50``

在此示例中，该单位将以 50 法力（而非 mana_max）开局。mana_start 的默认值为 0。如果 mana_start 为 0 或负数，则改用 mana_max。

provides_survival
==================

SoundRTS 1.2 alpha 9 新增。

``provides_survival 1``

只要拥有至少一个 "provides_survival" 等于 1 的单位（或建筑），就能防止玩家在多人游戏中落败（单人战役除外）。受影响的触发器是 "no_building_left"。默认情况下只有建筑将此属性设为 1。建筑工地的该属性被设为 0 且无法更改。

victory_time
=============

SoundRTS 1.4.5.8 新增。

``victory_time <秒>``

默认值为 0（无胜利倒计时）。在**已建成**的建筑上大于 0 时，该建筑一出现即开始倒计时。到期且建筑仍在，则其拥有者（及同盟胜利阵营）获胜。摧毁该建筑会取消倒计时。

适用于任意 ``class building``，不限于原版奇观。示例（帝国时代风格奇观）：

::

    def wonder
    class building
    cost 100 120
    time_cost 900
    hp_max 2500
    requirements imperial_age
    count_limit 1
    victory_time 300

原版含 ``wonder``（奇观），``victory_time 300``（建成后 5 分钟）。语音：TTS 5720（开始）、5721（取消）、5722（剩余）。

storage_bonus
==============

`storage_bonus <资源 0 的加成> <资源 1 的加成> ...`

例如，"storage_bonus 0 1" 会为木材（第二种资源类型）带来 +1 加成。

加成归该单位的拥有者所有。
加成不叠加：每种资源类型只会应用最高的那个加成。

damage_vs
==========

注意：自 SoundRTS 1.4 起，单一的 ``damage`` / ``armor`` 体系
已被拆分的近战/远程体系（``mdg`` / ``rdg`` / ``mdf`` / ``rdf`` ...）取代。
参见下文的 `Combat system (since 1.4)`_。保留旧的 ``damage_vs`` 文档仅供参考及旧模组使用。

（针对特定单位的伤害）

`damage_vs [<类型名列表> <伤害>] ...`

定义针对某些单位类型的特定伤害。
默认值在 unit.damage 中定义。

一种对骑士更高效、对步兵或农民效率更低的长枪兵示例：

`damage 2 ; 默认伤害`

``damage_vs knight 7 footman peasant 1``

ability
>>>>>>>

注意：自 SoundRTS 1.4 起，各种能力统一归于 ``class skill``\ `` （参见下文`` `Skills (class skill)``_``）`。这里记录的 ``effect`` 属性仍适用于技能以及 ``class effect`` 定义。

effect
=======

`effect <效果类型> [参数]`

默认值：（无）

效果是某项能力的属性。当某单位使用某项能力时，该效果会生效，除非未指定任何效果类型。

其他属性可以修改效果：effect_target_ 和 effect_range_。

apply_bonus
^^^^^^^^^^^^

`effect apply_bonus <属性名>`

提升受影响单位的某项属性。其数值定义在该单位名为 "<属性名>_bonus" 的属性中。
例如，"effect apply_bonus damage" 会在每个受影响单位的定义中查找名为 "damage_bonus" 的属性。
这样，享受相同升级的不同单位可以拥有不同的加成数值。

bonus
^^^^^^

`effect bonus <属性名> <值>`

将受影响单位的某项属性提升指定数值。

单位过滤写在下一行 ``effect_bonus_targets``（勿写在 ``effect bonus`` 同一行）::

    effect bonus mdg_range 1
    effect_bonus_targets mangonel onager
    effect bonus rdg_range 1
    effect_bonus_targets scorpion trebuchet -petard

``effect_bonus_targets`` 作用于紧邻的上一行 ``effect bonus``（仍需单位 ``can_use_tech`` 含该科技）。前缀 ``-`` 表示排除（与 ``phase_bonus_targets`` 相同），例如 ``effect_bonus_targets soldier -building``。别名 ``tech_effect_targets`` / ``effect_targets`` 仍可用。

至少以下属性应当有效：damage、armor、range、heal_level、speed、hp_max、hp。

- ``effect bonus hp_max N`` / ``hp_max N%``：只提高生命上限，**不**改当前生命。
- ``effect bonus hp N`` / ``hp N%``：当前生命与上限同时增加（固定值两端同加；百分比按原上限算出增量后两端同加）。需要「研究后现有单位也回血」时用 ``hp``（如血统、织布机）。

``projectile_lead`` 为 0/1 战斗开关，可用 ``effect bonus projectile_lead 1`` 施加（详见上文 *projectile_lead*）。属性详情里该字段的 ``+1`` 不播报。

info
^^^^^

``effect info <tts_id>…``

仅用于科技/技能**属性界面**播报说明文字（无运行时数值效果）。可与其它 ``effect`` 并存，例如弹道学：``effect info`` + ``effect bonus projectile_lead 1``。

conversion
^^^^^^^^^^^

``effect conversion``\ （无参数）

将目标移入施法者的部队。

如果目标不是施法者的敌人，则什么都不会发生。

相关属性的允许取值：

* effect_target：ask
* effect_range：square、nearby、anywhere

TODO：添加一个 <limit>，以便选取目标格子中的单位（而不必瞄准某个单位）

raise_dead
^^^^^^^^^^^

`effect raise_dead <存活时长（秒）> <单位类型与数量>`

按单位列表的顺序，从目标格子里的尸体中在该格子创建所需单位。如果尸体不足，列表末尾的单位将不会被创建。除非 <存活时长> 设为 0，否则这些单位会在 <存活时长> 秒后消失。

如果目标格子里没有尸体，该命令将不会执行。

相关属性的允许取值：

* effect_target：self、ask、random
* effect_range：square、nearby、anywhere

recall
^^^^^^^

``effect recall``\ （无参数）

类似传送。把玩家位于目标格子的单位传送回施法者所在的格子。建筑不受影响。盟友单位也不受影响。

如果目标格子里没有单位，该命令将不会执行。

相关属性的允许取值：

* effect_target：ask、random
* effect_range：nearby、anywhere

resurrection
^^^^^^^^^^^^^

`effect resurrection <上限>`

复活躺在目标格子里、属于施法者部队的尸体，最多复活 <上限> 个单位。最旧的尸体最先被复活。生命值恢复到其最大值的三分之一。

如果目标格子里没有同一部队单位的尸体，该命令将不会执行。

相关属性的允许取值：

* effect_target：self、ask、random
* effect_range：square、nearby、anywhere

summon
^^^^^^^

`effect summon <存活时长（秒）> <单位类型与数量>`

在目标格子创建所需单位并将其加入施法者的部队。除非 <存活时长> 设为 0，否则被召唤的单位会在 <存活时长> 秒后消失。

可选技能属性（菌毯肿瘤示例）::

    summon_requires_build_field creep
    summon_requires_marked_field 1

``summon_requires_marked_field 1`` 要求目标格为已标记 建造场（仅实时供能不够）。女王生成肿瘤时不写此项。

deploy
^^^^^^^

``effect deploy \<存活时长（秒）\> [\<数量\>] \<效果类型\>``

在目标格子部署 ``class effect`` 实体（范围伤害、治疗区域、侦测等），持续指定秒数后消失。
与 ``effect summon`` 不同：仅用于 ``class effect``，属性界面显示伤害/治疗参数，而非「召唤」。

示例（核打击、灵能风暴）::

    effect deploy 5 sc_nuclear_blast
    effect deploy 3 sc_psi_storm_fx

可选数量（同一格多个效果实体）::

    effect deploy 5 2 greek_fire

同样支持 ``summon_requires_build_field`` / ``summon_requires_marked_field``。

相关属性的允许取值：

* effect_target：self、ask、random
* effect_range：square、nearby、anywhere

harm_target（since 1.4.4.6）
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

单体伤害。两种语法：

* **固定真实伤害**（绕过护甲）：``effect harm_target <数值>``
* **战斗管线伤害**（护甲、暴击、溅射等）：``effect harm_target mdg`` 或 ``effect harm_target rdg``

技能上的非零 ``mdg`` / ``rdg`` 等战斗属性会覆盖施法者。示例见 ``mods/wuxia/rules.txt`` 的 ``skill_lipi`` / ``skill_lipi_mdg``。

可用 ``harm_target_type`` 过滤目标（默认仅敌人）；详见 `技能专篇 <skills-and-effects.htm>`_。

harm_area（since 1.4.4.6）
^^^^^^^^^^^^^^^^^^^^^^^^^^^

范围伤害：

* **固定真实伤害**：``effect harm_area <伤害> <半径>``
* **战斗管线**：``effect harm_area mdg <半径>`` 或 ``effect harm_area rdg <半径>``

半径可省略，此时使用技能的 ``effect_radius``。示例：``skill_heng_sao``、``skill_heng_sao_mdg``（wuxia mod）。

burst（since 1.4.4.6）
^^^^^^^^^^^^^^^^^^^^^^^

技能连击（**不同于**单位 ``damage_seq`` 连发攻击，见 `burst-attacks.htm <../player/burst-attacks.htm>`_）::

    effect burst mdg <次数> (interval <秒>) (window <秒>)
    effect burst rdg <次数> (delays <t1> <t2> …)

伤害取自技能或施法者的 ``mdg`` / ``rdg``。示例：``skill_jifengci``（wuxia mod）。

push（since 1.4.4.6）
^^^^^^^^^^^^^^^^^^^^^

``effect push <距离>`` — 击退敌方目标并寻找可站立格。示例：``skill_moli_dan``（wuxia mod）。

buffs / debuffs（技能施加）
^^^^^^^^^^^^^^^^^^^^^^^^^^^^

``effect buffs <buff名> …`` / ``effect debuffs <debuff名> …``

对目标施加增益或减益（``debuffs`` 仅对敌人）。伤害反弹无独立 ``effect reflect``，须在 buff 上写 ``reflect_percent`` 再用 ``effect buffs`` 施加（wuxia ``b_douzhuan``）。

完整说明见 `技能专篇 <skills-and-effects.htm>`_。

teleportation
^^^^^^^^^^^^^^

``effect teleportation``\ （无参数）

把玩家位于施法者格子里的单位移动到目标格子。建筑不受影响。盟友单位也不受影响。

如果目的地与施法者所在格子相同，则什么都不会做。

相关属性的允许取值：

* effect_target：ask、random
* effect_range：nearby、anywhere

effect_target
==============

`effect_target <选择方式>`

决定如何选择目标。

默认值：self

可能取值：

* self：目标将是施法者（如果目标必须是一个地点，则为施法者所在位置）
* ask：用户界面会要求选择一个目标
* random：游戏会随机选择一个格子作为目标

effect_range
=============

`effect_range <距离>`

决定施法者与目标之间的距离。

默认值：6

特殊值：inf（无限）

如果当前距离大于所需距离，施法者会尝试移动到更近的位置，并从那里使用该能力。

effect_radius
==============

`effect_radius <距离>`

决定效果作用范围的半径。范围的中心是目标。

默认值：6

特殊值：inf（无限）

.. _combat-system-since-1-4:

Combat system (since 1.4)
--------------------------

自 1.4 起，最终伤害为叠加式：``final_mdg = mdg + mdg_vs`` （``rdg``、``mdf``、``rdf`` 同理）。当基础伤害为 0 且在 ``def parameters`` 中 ``minimal_damage`` 为 0 时，该单位将不会攻击。

主要近战/远程属性：

- ``mdg`` / ``rdg``：基础伤害
- ``mdg_vs`` / ``rdg_vs``：针对特定单位类型的加成。写法二选一（可混用；**多行会合并**，不会后写覆盖前写）::

      mdg_vs building 150 siege_unit 40
      mdg_vs building 150
      mdg_vs siege_unit 40

  其它 ``*_vs`` 键值对属性（如 ``rdg_vs``、``mdg_hit_rate_vs``、``menace_vs``）同样支持一行多对与多行合并。
- ``mdf`` / ``rdf``：防御
- ``mdg_range`` / ``rdg_range``、``mdg_cd`` / ``rdg_cd``、``mdg_ready`` / ``rdg_ready``
- ``mdg_projectile`` / ``rdg_projectile``：投射物标志（高地射程加成、低击高规则）
- ``mdg_projectile_speed`` / ``rdg_projectile_speed``：分路投射物飞行速度（格/秒；取代 delay / 共用 projectile_speed）
- ``projectile_lead``：远程投射物是否预判移动目标（0/1；通常由科技 ``effect bonus`` 打开）
- 帝国时代 2 特色科技常用引擎钩子（不写死文明名）：``unpack_time`` / ``pack_time``（见下文 *打包 / 拆包*）、``gather_byproduct``（如造纸术伐木附带黄金）、``kill_resource_vs``（如酋长：击杀匹配类型单位时杀手获得指定资源；``effect bonus kill_resource_vs peasant resource1 5``，类型按 ``type_name`` / ``is_a`` 匹配，资源为 ``resourceN`` 或 ``gold``/``wood`` 等别名）、升级上的 ``reveal_map``（环球航行探索全图）
- ``mdg_splash`` / ``rdg_splash``、``mdg_radius`` / ``rdg_radius``、``mdg_splash_decay``
- ``mdg_splash_vs`` / ``rdg_splash_vs``、``mdg_splash_decay_min_vs`` / ``rdg_splash_decay_min_vs``：按**被溅到的单位**加减伤害/衰减（不按瞄准目标改整池）；基础 ``mdg_splash`` 仍随机分摊
- ``rdg_pierce_line`` / ``mdg_pierce_line``、``*_pierce_width``、``*_pierce_max``：投射物沿线穿透（见下文；帝国 2 弩炮式）。与 ``mdg_piercing`` 不是一回事
- ``rdg_bounce`` / ``mdg_bounce``、``*_bounce_range``、``*_bounce_decay``：命中后弹跳至附近敌军（见下文；星际飞龙飞镰虫式）。不是溅射，也不是沿线穿透
- ``mdg_targets`` / ``rdg_targets``：``ground``、``air``、``unit``、``building`` 或类型名
- ``mdg_crit`` / ``rdg_crit``、``mdg_crit_rate`` / ``rdg_crit_rate``、``crit_vs``
- ``mdg_piercing`` / ``rdg_piercing``（无视护甲百分比；不是沿线穿透）、``piercing_vs``
- ``mdg_explode`` / ``rdg_explode``、``exp_dgf``、``exp_hp_cost``、``mdg_explode_vs``
- 触发器变量：``on_death_add_var`` / ``on_death_set_var`` / ``on_death_*_global``（单位死亡改计数）；技能 ``effect add_var`` / ``set_var`` / ``add_global`` / ``set_global``。地图 DSL 见地图手册「变量、分支、循环与可重复触发」
- 单位**所在地形**上的修正（自 1.4.5.0，1.4.5.1 起百分比）：``mdg_on_terrain`` / ``rdg_on_terrain``、``mdg_cd_on_terrain`` / ``rdg_cd_on_terrain``、``charge_*_terrain`` 等使用小数百分比（``.33`` = ±33%%）；地形 ``class terrain`` 上可用 ``speed_vs`` / ``cover_vs`` / ``dodge_vs`` / ``mdg_vs`` 等按单位类型修正。详见 ``building-land-terrain.rst`` *单位在地形上的战斗修正*

沿线穿透（规则驱动，对齐帝国 2 弩炮）
>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>

与 ``mdg_piercing`` / ``rdg_piercing``（无视护甲百分比）不是一回事：这是**射线上的额外命中**。

投射物沿射击者到瞄准点的线段，对靠近线段的**敌方**再结算一次伤害（不含主目标）。主目标未命中时仍可穿透。不伤友军。额外命中按距射击者从近到远；伤害与对该单位的 ``rdg`` / ``mdg``（含 ``*_vs``）相同，再按 ``*_pierce_decay`` 缩放（弩炮沿线一半）。

- ``rdg_pierce_line`` / ``mdg_pierce_line``：0/1，开启远程 / 近战投射物穿透
- ``rdg_pierce_width`` / ``mdg_pierce_width``：半宽（格）；省略或 0 时按 0.5
- ``rdg_pierce_max`` / ``mdg_pierce_max``：额外命中上限；0 或不写 = 不限
- ``rdg_pierce_decay`` / ``mdg_pierce_decay``：额外命中在护甲之后保留的伤害百分比；0 或不写 = 100（满伤）。帝国 2 弩炮为 50（主目标满伤，沿线其余一半，等同射偏箭）

示例（aoe2 弩炮）::

    rdg_projectile 1
    rdg_pierce_line 1
    rdg_pierce_width 0.5
    rdg_pierce_decay 50

弹跳（规则驱动，对齐星际争霸飞龙）
>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>

与圆形溅射（``rdg_splash``）和沿线穿透（``rdg_pierce_line``）都不是一回事：这是**主目标命中之后**，再跳到附近另一名敌军。

每跃选距上一名受害者最近、且尚未被本链打过的敌方单位（须符合 ``rdg_targets`` / ``mdg_targets``）。不伤友军。主目标未命中则不弹跳。伤害按对该单位的 ``rdg`` / ``mdg``（含 ``*_vs``）再乘以每跃衰减。

- ``rdg_bounce`` / ``mdg_bounce``：额外跃次数；0 或不写 = 关闭。飞龙为 2（共打 3 个目标）
- ``rdg_bounce_range`` / ``mdg_bounce_range``：每跃最大距离（格）；省略或 0 时用 ``rdg_range`` / ``mdg_range``
- ``rdg_bounce_decay`` / ``mdg_bounce_decay``：每跃保留的伤害百分比（四舍五入）；省略或 0 时按 33（9→3→1）

示例（星际模组飞龙）::

    rdg_projectile 1
    rdg_bounce 2
    rdg_bounce_range 3
    rdg_bounce_decay 33

打包 / 拆包（规则驱动，对齐帝国 2 巨型投石机）
>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>

任意单位可在 ``rules.txt`` 启用帝国 2 式打包/拆包（不写死单位名）。界面用语对齐原版：**打包** / **拆包**（不是「架设」）。

======= ================ ============================================================
字段      类型             含义
======= ================ ============================================================
``packable`` 0/1         启用（需正的 ``unpack_time`` / ``pack_time``）
``unpack_time`` 秒       拆包（展开开火）时长；内部为 PRECISION 毫秒
``pack_time`` 秒         打包（收起行军）时长；省略则用 ``unpack_time``
``spawn_packed`` 0/1     出生为打包态（默认 1）或已拆包（0）
``packed_mdf`` / ``packed_rdf``  可选：打包态近战/远程护甲
======= ================ ============================================================

行为：

- **打包态**：可移动，不可攻击。**拆包态**：可攻击，不可移动。
- 移动指令会自动打包；攻击指令会自动拆包。**停止**可立刻取消进行中的切换。
- 进度与训练相同：``completeness,0..10`` → ``proportion_*``。
- 菜单命令：``pack``（打包）/ ``unpack``（拆包）。

示例（aoe2 巨型投石机）::

    packable 1
    spawn_packed 1
    unpack_time 11
    pack_time 11
    packed_mdf 2
    packed_rdf 8

自动威胁度 / 选敌优先级（自 1.4.5.2）
>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>

单位属性 ``menace`` 不再等于「伤害」。未在 rules 中写死绝对值时，引擎用**多维战斗评分**作为威胁度，用于：

- 单位自动选敌（按威胁从高到低；非 ``timers`` 电脑还可与 ``mdg_vs``/``rdg_vs`` + ``counter_skill`` 加权，见 ``aimaking.rst``）
- 格内敌方威胁求和等 AI 决策

**自动评分纳入的维度**（取主武器：``mdg``/``rdg`` 中伤害较高的一路）：

- 伤害、命中（``mdg_hit_rate``/``rdg_hit_rate``，0 视为 100%%）、冷却（``*_cd``）、前摇（``mdg_ready``/``rdg_ready``，不是弹道 ``*_delay``）
- 生命（当前 ``hp``，否则 ``hp_max``）、防御（``max(mdf, rdf)``）、闪避（``max(mdg_dodge_rate, rdg_dodge_rate)``）
- 射程、移速

命中字段旧名 ``mdg_cover`` / ``rdg_cover`` 不再作别名（地形 ``cover`` 不变）。
闪避字段旧名 ``mdg_dodge`` / ``rdg_dodge`` 不再作别名（地形 ``dodge_vs`` 与 style 闪避音效不变）。

大致：先算有效 DPS（伤害 × 命中 /（冷却+前摇）），再乘生存与射程/移速修正。

**rules 可选覆盖**（单位 def）：

======= ================== ==========================================================
字段      类型               含义
======= ================== ==========================================================
``menace`` 绝对值            固定威胁；**不**随升级/血量变化；盖掉自动多维
``menace_mult`` 权重（默认 1）  乘在自动多维底分上（随伤害升级等仍会变）
``menace_vs`` 绝对值 vs 类型   对该观察者类型（及 ``is_a``）的固定威胁；选敌时优先于下两项
``menace_mult_vs`` 权重 vs 类型 对该观察者：自动多维底分 × 权重
======= ================== ==========================================================

查有效威胁（``menace_versus``）顺序：``menace_vs`` → ``menace_mult_vs`` → 全局 ``menace``/``menace_mult``/自动分。

示例::

    def knight
    mdg 6
    menace_mult 1.5

    def archer
    rdg 5
    menace_vs knight 3
    menace_mult_vs mage 1.2

**parameters 可调权重**（只调「生存/机动」等项的比重；伤害+冷却+前摇+命中始终进入 DPS 核心，无单独旋钮）::

    def parameters
    menace_armor_weight 1
    menace_dodge_weight 1
    menace_range_weight 0.15
    menace_speed_weight 0.2
    menace_hp_ref 50

- ``menace_armor_weight`` / ``menace_dodge_weight``：防御、闪避在生存项中的权重（默认 1）
- ``menace_range_weight`` / ``menace_speed_weight``：每单位射程、移速的加成系数（默认 0.15 / 0.2）
- ``menace_hp_ref``：血量归一参考（默认 50），用于把综合分压到与旧「伤害威胁」相近的量级

建议：会随科研成长的战斗单位优先用 ``menace_mult`` / ``menace_mult_vs``；仅当刻意固定优先级时才写绝对 ``menace`` / ``menace_vs``。

冲锋与反冲锋（自 1.4.0.1 起）

冲锋：配置了冲锋属性的单位在有效距离内接敌时，可发动一次高伤害冲锋攻击。冲锋完成后进入
冷却，期间只造成普通 ``mdg`` / ``rdg`` 伤害；冷却结束后须将单位拉开至超过冲锋有效距离，
才能对同一目标再次冲锋。

冲锋伤害（加法，非倍率）::

    冲锋伤害 = (mdg + mdg_vs) + (charge_mdg + charge_mdg_vs)

例如 ``mdg 6, charge_mdg 2`` 时基础部分为 ``6 + 2 = 8``，再按与目标距离在
``charge_mdg_dist`` 内做衰减（近处约 50%，远处接近 100%）。远程同理，将 ``mdg`` 换为
``rdg``、``charge_mdg`` 换为 ``charge_rdg``。

冲锋属性（近战 / 远程各有一套，远程将 ``mdg`` 换为 ``rdg``）：

- ``charge_mdg`` / ``charge_rdg`` — 冲锋额外伤害加值
- ``charge_mdg_vs`` / ``charge_rdg_vs`` — 对特定单位类型的冲锋加值
- ``charge_mdg_cd`` / ``charge_rdg_cd`` — 冲锋冷却（毫秒）
- ``charge_mdg_dist`` / ``charge_rdg_dist`` — 冲锋有效距离上限
- ``charge_mdg_min_dist`` / ``charge_rdg_min_dist`` — 冲锋最小触发距离（0 表示不限）
- ``charge_mdg_splash`` / ``charge_rdg_splash`` — 冲锋溅射伤害
- ``charge_mdg_radius`` / ``charge_rdg_radius`` — 冲锋溅射半径
- ``charge_mdg_splash_decay_min`` / ``charge_rdg_splash_decay_min`` — 溅射最小衰减（0.0–1.0）

示例（战役骑士）::

    def knight
    mdg 3
    charge_mdg 2
    charge_mdg_cd 10
    charge_mdg_dist 15
    charge_mdg_min_dist 3
    charge_mdg_splash 1
    charge_mdg_radius 1
    charge_mdg_splash_decay_min 0.5

反冲锋：专门克制冲锋。当具有反冲锋的单位在有效距离内拦截 正在冲锋的敌人时，会打断对方
冲锋（对方本次按普通攻击结算），并对攻击者造成反冲锋伤害。

反冲锋伤害（加法）::

    反冲锋伤害 = 对方 (mdg/rdg + mdg_vs/rdg_vs) + 对方 (charge_mdg/charge_rdg + charge_mdg_vs/charge_rdg_vs)
               + 自身 (op_charge_mdg/op_charge_rdg + op_charge_mdg_vs/op_charge_rdg_vs)

反冲锋属性：

- ``op_charge_mdg`` / ``op_charge_rdg`` — 反冲锋额外伤害加值
- ``op_charge_mdg_vs`` / ``op_charge_rdg_vs`` — 对特定攻击者类型的加值
- ``op_charge_mdg_cd`` / ``op_charge_rdg_cd`` — 反冲锋冷却
- ``op_charge_mdg_dist`` / ``op_charge_rdg_dist`` — 反冲锋有效距离（0 表示不限）

``音效（``style.txt``）`：``charge_success``、``charge_failed``、``op_charge``。战斗相关还有
``critical_hit``、``piercing_triggered``。

注意：自伤不会触发冲锋；地面冲锋溅射不影响空中单位。

连发 / 序列攻击（``damage_seq``，自 1.3.8.2 起，1.4.3.6 增强）
----------------------------------------------------------------

一次攻击可在冷却周期内快速连击多次 （类似帝国时代诸葛弩）。须先定义 ``mdg`` / ``rdg``，再写
``damage_seq``：

``damage_seq mdg|rdg \<次数\> [(damage d1 d2 ...)] [(secondary 穿刺 近战)] [(interval 秒)]``

- 手动分段：``(damage 6 3 3)`` — 各段为整数，总和须等于 ``mdg`` / ``rdg`` 基础值
- 自动均分 （1.4.3.6 起）：省略 ``(damage ...)`` 时按次数均分基础伤害（支持小数，如
  ``rdg 7.5`` 配 3 次 → 每发 2.5）
- **次级箭（AoE2 诸葛弩，完全对齐）**：``(secondary 3 0)`` — 首发 = 单位实时 ``rdg``/``mdg``
  （吃升级），并附带固定近战分量；第 2 发起 = 固定穿刺 + 近战（**不吃**铁匠/化学等攻击升级）。
  近战可为 ``0``（对负近战护甲如冲车仍造成伤害）。此模式**不要求**伤害总和等于基础值。
- 间隔：``(interval 0.25)`` 为每发之间的秒数；多段且未写 interval 或为 0 时默认 0.25 秒
- 上限：单次攻击最多 6 段
- 判定：每段独立计算命中、暴击、debuff；次级箭默认 100% 命中
- 冷却：``mdg_cd`` / ``rdg_cd`` 在`` 整轮连发结束后``才开始
  （下一轮 = ``(次数-1)×interval + cd``，再加 ``ready``）
- 音效：每发触发 ``launch_mdg`` / ``launch_rdg``；可在 ``style.txt`` 写多个音效 ID
  （如 ``launch_rdg 1042 1042 1042``）

远程连发示例（内置 ``repeating_crossbowman`` 诸葛弩手，均分模式）::

    def repeating_crossbowman
    rdg 6
    rdg_cd 2.5
    rdg_range 4
    rdg_projectile 1
    damage_seq rdg 3 (interval 0.25)

AoE2 DE 诸葛弩（``mods/aoe2``；精锐为 5 箭）::

    def chu_ko_nu
    rdg 8
    rdg_cd 2.77
    rdg_ready 0.23
    damage_seq rdg 3 (secondary 3 0) (interval 0.23)

近战手动分段示例::

    def footman
    mdg 12
    mdg_cd 1.5
    mdg_range 6
    damage_seq mdg 3 (damage 6 3 3) (interval 0.2)

详见 ``../player/burst-attacks.htm``。

Weapons and armor (since 1.4.1.3)
----------------------------------

武器（``class weapon``）和护甲（``class armor``）承载战斗数值。单位引用它们::

    def footman
    class soldier
    weapons sword bow     ; 第一件武器为默认/主武器
    auto_weapon_switch 1  ; 1 = 战斗中按射程自动换武器
    armor light_armor

玩家用 A / Shift+A 或 B 然后 X 切换武器。手动切换优先于自动切换。
单位与已装备物品上的数值相加。武器像单位一样支持继承。

Buffs and debuffs (since 1.3.9.8, extended in 1.4.1.7)
-------------------------------------------------------

通过 ``buffs`` / ``debuffs`` 附加到攻击上，或通过技能的 ``effect buffs`` / ``effect debuffs`` 附加。

``reflect_percent``（整数百分比）可在 buff 上配置伤害反弹，由技能 ``effect buffs`` 施加；无独立 ``effect reflect``。示例：``mods/wuxia/rules.txt`` 的 ``b_douzhuan``。

多属性增益示例::

    def HealEnhancementBuff
    class buff
    stat heal_level heal_cd heal_radius
    v 1 1500 6
    duration 300
    temporary 1

触发模式：

1. 默认 — 攻击命中后触发
2. ``is_active 1`` — 发起攻击时触发（主动型）
3. ``is_passive 1`` — 遭受攻击时触发（被动型），配合 ``trigger_condition``\ `` （例如`` ``hp \< 20``\ `）` 和 ``passive_trigger_rate``

触发几率（百分比，默认沿用普通攻击率）：

- ``mdg_trigger_rate`` / ``rdg_trigger_rate`` — 普通伤害触发
- ``charge_mdg_trigger_rate`` / ``charge_rdg_trigger_rate`` — 冲锋伤害触发
- ``op_charge_mdg_trigger_rate`` / ``op_charge_rdg_trigger_rate`` — 反冲锋触发

.. _skills-class-skill:

Skills (class skill)
---------------------

用 ``class skill`` 定义技能，取代 ``class ability``::

    def fireball
    class skill
    mana_cost 50
    cost 10 0
    time_cost 30
    effect harm_target 60
    effect_target ask
    effect_range 12
    cooldown 10

``can_use_tech`` 用于升级；``can_use_skill`` 用于技能。

1.4.4.6 起支持 ``harm_target``、``harm_area``、``burst``、``push``、``effect buffs`` / ``debuffs`` 等通用效果；官方演示见 ``mods/wuxia/rules.txt``。详见 `技能 / 治疗 / 效果 <skills-and-effects.htm>`_。

**技能触发方式（since 1.4.4.6）**

学会的技能写在 ``can_use_skill``。手动与自动可并存：

+------------------+--------------------------------------------------+
| ``manual_use 1`` | 出现在命令菜单（默认 1）                         |
+------------------+--------------------------------------------------+
| ``auto_trigger 1`` | 战斗中自动触发                               |
+------------------+--------------------------------------------------+
| ``trigger_timing`` | 见下表                                       |
+------------------+--------------------------------------------------+

+-----------------------+----------------------------------------------+---------------------------+
| ``trigger_timing``    | 时机                                         | 旧列表（兼容）            |
+=======================+==============================================+===========================+
| ``on_hit`` （默认）   | 命中敌人后                                   | ``active_trigger_skills`` |
+-----------------------+----------------------------------------------+---------------------------+
| ``on_attack``         | 发起攻击时附加，普攻继续                     | ``attack_trigger_skills`` |
+-----------------------+----------------------------------------------+---------------------------+
| ``on_attack_replace`` | 发起攻击时释放，替代本次普攻                 | ``attack_replace_skills`` |
+-----------------------+----------------------------------------------+---------------------------+
| ``on_damaged``        | 被敌人命中时（被动）                         | ``passive_trigger_skills``|
+-----------------------+----------------------------------------------+---------------------------+

触发概率：``active_trigger_rate`` / ``passive_trigger_rate`` （1–100）；近战/远程可分别写 ``mdg_trigger_rate`` / ``rdg_trigger_rate`` （>0 时覆盖 active 率）。

触发条件：``trigger_condition hp < 30`` （``hp``/``mana`` 按百分比比较）；或简写 ``hp_threshold 30``。**仅** ``on_hit`` / ``on_damaged`` 检查条件；``on_attack`` / ``on_attack_replace`` 不检查。

自动触发同样消耗法力、进入冷却；``ready`` 前摇与手动释放一致。

示例（受击被动）::

    def skill_thorns
    class skill
    auto_trigger 1
    manual_use 0
    trigger_timing on_damaged
    passive_trigger_rate 30
    effect harm_target 10
    effect_target ask

示例（替代普攻）::

    def skill_flame_strike
    class skill
    auto_trigger 1
    trigger_timing on_attack_replace
    active_trigger_rate 100
    effect harm_target mdg
    effect_target ask
    effect_range 1
    mdg 15
    mana_cost 10
    cooldown 3

完整说明与四种 timing 的更多示例见 `技能专篇 <skills-and-effects.htm>`_ 的「技能触发方式」一节。

Effects (class effect, since 1.4.1.7)
--------------------------------------

伤害与治疗拆分为详细参数::

    def exorcism
    class effect
    harm_level 2
    harm_cd 7.5
    harm_radius 6
    harm_target_type undead
    debuffs b_slow

同理：``heal_level``、``heal_cd``、``heal_radius``、``heal_target_type``；
``heal_garrisoned 1`` 时只治疗本单位 ``inside`` 中的乘客/驻军（默认 ``0`` 仍为范围或单体瞄准）；
``hp_regen_cd``、``mana_regen_ready`` 等。详见 `技能 / 治疗 / 效果 <skills-and-effects.htm>`_。

转化科技（规则驱动，无科技名硬编码）
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

``effect conversion`` 可按已研究科技上的**属性**限制目标、抗性与休息，引擎不检查 ``redemption`` 等类型名::

    def monk
    conversion_tech_gated 1   ; 启用下列「允许/休息」规则
    conversion_cleric 1       ; 作为目标时需对方有 conversion_allows_monk

    def atonement
    class upgrade
    conversion_allows_monk 1

    def redemption
    class upgrade
    conversion_allows_siege 1
    conversion_allows_building 1

    def heresy
    class upgrade
    conversion_victim_dies 1

    def faith
    class upgrade
    conversion_channel_scale_num 5
    conversion_channel_scale_den 3
    conversion_channel_bonus_time 2

    def theocracy
    class upgrade
    conversion_rest_only_success 1

    def town_center
    conversion_immune 1       ; 即使有 allows_building 也不可转化

转化失败（间隔掷骰，规则驱动）
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

技能写 ``conversion_interval`` 后按决定版间隔掷骰；不写则仍是读条结束必成::

    def a_conversion
    class skill
    time_cost 6
    conversion_interval 1.25
    conversion_min_intervals 5
    conversion_max_intervals 9
    conversion_chance 38
    ; conversion_fail_at_max 1   ; 可选：上限那拍也可整段失败

    def building
    conversion_min_intervals 15
    conversion_max_intervals 25
    conversion_chance 8

    def scout_cavalry
    conversion_min_intervals 8
    conversion_max_intervals 10
    conversion_resist 2          ; 概率变为 chance / resist

    def faith
    class upgrade
    conversion_min_intervals_bonus 4
    conversion_max_intervals_bonus 4

热身间隔不掷骰；之后每拍按 ``conversion_chance``（再除以 ``conversion_resist``）。未到上限失败则继续念咒，并可在技能 ``style.txt`` 写 ``conversion_miss``。上限默认必成；``conversion_fail_at_max 1`` 时上限失败会休息并播 ``conversion_fail``。

属性界面可读说明仍用 ``effect info <tts_id>``。实现见 ``world_conversion.py``。

Phase system (since 1.4.2.4)
-----------------------------

``class phase`` 在不升级基地的情况下推进游戏时代::

    def dark_age
    class phase
    cost 0 0
    time_cost 0

    def feudal_age
    class phase
    cost 10 15
    time_cost 130
    phase bonus mdg 1 hp_max 5 cost -2 0 time_cost -5
    units_auto_upgrade 0
    phase_bonus_targets soldier

也可写多组「加成 + 目标」配对（每组 ``phase_bonus_targets`` 只作用于紧邻的上一组 ``phase bonus``）::

    phase bonus mdg 1 mdf 2
    phase_bonus_targets footman knight
    phase bonus rdg 2 rdf 2
    phase_bonus_targets archer

兼容旧写法：先写 ``phase_bonus_targets`` 再写 ``phase bonus``（同一组）。连续多行 ``phase bonus`` 中间没有新的 ``phase_bonus_targets`` 时会合并到同一组。

``phase_bonus_targets``（别名 ``phase_targets``）可选，控制哪些单位获得对应 ``phase bonus`` 中的非成本项加成（成本类加成始终作用于玩家全局）。留空表示所有单位受益。可写类别名（``soldier``\ 、``worker``\ 、``building``\ 、``unit`` 等）、具体单位名（``footman knight``），或 ``is_a`` 继承链中的类型名；任一正向项命中即匹配。前缀 ``-`` 表示排除，例如 ``phase_bonus_targets -building`` 表示除建筑外的所有单位；可与正向项混用，例如 ``phase_bonus_targets soldier -footman``。


时代奖励也可写在阵营上（自 1.4.6.9），引擎**不硬编码文明名**::

    def feudal_age
    class phase
    phase bonus
    units_auto_upgrade 1

    def britons
    class race
    on_phase castle_age rdg_range 1 aoe_archer longbowman

    def chinese
    class race
    research_cost_discount feudal_age -10% castle_age -15% imperial_age -20%

    def byzantines
    class race
    advance_cost_discount imperial_age -33%

- ``on_phase``：某个 ``class phase`` 进入 upgrades 时，给列出单位加属性（类似 effect bonus）。
- ``research_cost_discount``：按已达最高时代替换科技费%；只影响研究与 upgrade_to。
- ``research_cost_tech_discount``（自 1.5.1.4）：按"资源槽位 + 百分比 + 平减 + 科技列表"四元组给**指定**科技打折，与上一条 per-age 全局折扣**同时**生效。格式 ``research_cost_tech_discount <slot> <pct> <flat> <tech>…``，其中 ``slot`` = 0 食物 / 1 木头 / 2 黄金 / 3 石头；``pct`` 支持 ``-50%`` 这类百分号串（``pct * 100`` 由 ``effect_bonus_parse`` 解析）；``flat`` 留 0 即可（当前未启用）；末尾空格分隔列出 1 个或多个受影响的科技 type-name。叠加在 ``apply_research_cost_modifiers`` 末尾，与既有 ``research_cost_zero_slot`` 加和。可写在 ``on_phase`` 链 / ``def <upgrade>`` 块 / 文明 ``def <race>`` 块任意位置。例：保加利亚 Mill 三科技食物费 -50%： ``on_phase dark_age research_cost_tech_discount 0 -50% 0 horse_collar heavy_plow crop_rotation``。
- ``advance_cost_discount``：按购买的时代查表，只影响 AdvanceOrder。
- ``no_auto_upgrade 1``：跳过 units_auto_upgrade 自动变形；训练解析也要求该形态已在 ``player.upgrades``。
- ``line_upgrade 1``（自 1.4.6.9）：可研究的单位线形态。写入建筑 ``can_research``；研究后解锁训练并变形场上上一阶。时代 ``units_auto_upgrade`` **不会**自动升到该形态。训练菜单走 ``effective_can_train`` / ``resolve_trainable_unit_type``（``can_train`` 写线根即可）；费用默认按线根 ``cost``/``time_cost``（可用 ``train_cost``/``train_time`` 覆盖）。也可在科技上写 ``effect unit_line_upgrade <形态>``。引擎不硬编码单位名。详见 `单位线升级与最高阶训练 <unit-line-upgrade.htm>`_。

示例（帝国式剑线）::

    def militia
    class soldier
    can_upgrade_to man_at_arms

    def man_at_arms
    is_a militia
    cost 40 0 100 0
    time_cost 40
    requirements feudal_age
    line_upgrade 1
    can_upgrade_to long_swordsman

    def barracks
    class building
    can_train militia
    can_research man_at_arms long_swordsman

在建筑上::

    can_advance feudal_age

阶段使用 ``can_advance``\ `` （而非`` ``can_research``\ `）`。在建筑上按 V 查看当前阶段。

在 ``def parameters`` 中设置 ``hide_locked_commands 1`` 可隐藏尚未满足要求的命令。

``requirements`` 除了写具体类型名（全部满足，AND）外，还可要求“某分组的任意 N 座建筑”（自 1.4.5.8）::

    ; 建筑写 requirements castle_age 即自动属于 castle_age_buildings
    def stables
    class building
    requirements castle_age

    ; 时代推进 / 主基地升级都可复用同一分组
    def imperial_age
    class phase
    requirements castle_age any_buildings 2 castle_age_buildings

    def castle
    class building
    requirements any_buildings 2 castle_age_buildings

``any_buildings <n> <group>_buildings`` 去掉 ``_buildings`` 得到键，收集所有
简单 ``requirements`` 中包含该键的建筑。例如 ``castle_age_buildings`` 收集
写了 ``requirements castle_age`` 的建筑。主基地阶段同理：成员写
``requirements keep``，门槛写 ``any_buildings 2 keep_buildings``。

请用 ``castle_age_buildings`` 这类名字，不要直接写 phase 名。
分组参数不会触发 ``units_auto_upgrade``。

属性界面会显示「所属时代」：读取该建筑简单 ``requirements`` 里的 phase 名
（例如兵营 ``requirements feudal_age`` → 显示封建时代）。
市政厅等没有时代要求的建筑则不显示此项。

Economy (since 1.4.0.x)
------------------------

``population_cost`` 取代了 ``food_cost``。建筑可以生产或存放资源::

    auto_production 1       ; 自动生产（自灌仓等）；资源未满即可重启
    manual_production 1     ; 手动开始生产
    auto_cultivate 1        ; 自动耕种（农田）；储量抽空后才重启
    is_gather 1             ; 产出进入建筑储量，由工人运回基地
    resource_volume_max 8
    resource_volume_start 0
    production_type resource2
    production_time 18      ; 攒满一批资源所需秒数
    production_qty 8        ; 每轮产出数量（存入建筑储量）
    extraction_time 2       ; 工人从建筑开采耗时（秒）
    extraction_qty 8        ; 工人单次运载量

无 ``is_gather`` 时，无论自动还是手动生产，``production_type`` 每轮产出都会直接进入玩家资源库存 （如 ``gold_house``）::

    auto_production 1
    manual_production 1
    production_type resource1
    production_time 100
    production_qty 200

需要产出可拾取物品时，使用 ``production_item`` （与 ``production_type`` 二选一）::

    production_item gold_pile
    production_qty 1

| 属性 | 说明 |
| --- | --- |
| ``production_type`` | 生产的资源类型（与 ``production_time``\ 、``production_qty`` 共同定义生产能力） |
| ``production_time`` | 完成一轮生产所需时间（秒） |
| ``production_qty`` | 每轮产出量；无 ``is_gather`` 时入库玩家资源；有 ``is_gather`` 时写入建筑 ``resource_qty`` |
| ``auto_production`` | 为 ``1`` 时显示自动生产 命令；完成后自动开始下一轮；金矿屋等自产建筑用此项。星际气矿改为工人行程采集（见下文「矿床与气矿」），勿与农田 ``auto_cultivate`` 混用 |
| ``manual_production`` | 为 ``1`` 时显示手动生产 命令；每轮完成后需再次点击；与 ``auto_production`` 独立，须分别开启 |
| ``auto_cultivate`` | 农田等 ``is_gather`` 建筑的自动耕种；与 ``auto_production`` 对应 |
| ``manual_cultivate`` | 农田等的手动耕种；与 ``manual_production`` 对应，须单独设为 ``1`` |
| ``production_item`` | 生产的物品类型名；完成后在建筑旁生成可 ``pickup`` 的物品 |
| ``is_gather`` | 产出不进玩家库存，先存入建筑；工人 ``can_gather_building`` 该建筑类型后运回仓库 |
| ``resource_volume_max`` | 建筑内最大储量（如气矿 8） |
| ``resource_volume_start`` | 建成时初始储量（``0`` 表示空） |
| ``extraction_time`` / ``extraction_qty`` | 工人从建筑（或矿床）开采的耗时与单次数量 |

采集模式（自 1.4.6.9）
~~~~~~~~~~~~~~~~~~~~~~

支持两种采集机制，模组可任选：

1. **``trip``（默认）**：采满一次 ``gather_qty``（含 ``extraction_*``）后立刻送回——偏星际式一趟一采。
2. **``continuous``**：按每秒速率往运载里灌，达到 ``carry_capacity`` 后再送回——帝国2/4 式。

::

    def parameters
    gather_mode continuous          ; 全局默认（工人未写时生效）

    def peasant
    class worker
    gather_mode continuous          ; 也可只写在工人上
    carry_capacity 10               ; 运载上限（显示单位）
    carry_capacity_food_carcass 35  ; 可选：按矿床/建筑类型覆盖
    ; 速率：显式 gather_rate，或由 gather_qty/gather_time（含 extraction）推导
    gather_rate wood 0.39
    gather_rate goldmine 0.38

| 属性 | 说明 |
| --- | --- |
| ``gather_mode`` | ``trip``（默认）或 ``continuous``；可写在 ``parameters`` 或工人上 |
| ``carry_capacity`` | continuous 运载上限；0 则回退为单次 ``gather_qty`` |
| ``carry_capacity_<类型>`` | 按矿床/建筑类型覆盖运载（如猎物尸体） |
| ``gather_rate`` / ``gather_rate_<类型>`` | continuous 每秒采集量；未设则用 qty÷time |
| ``gather_from_shore`` | 矿床为 ``1`` 时，地面工人可从**相邻陆格**采集水路矿床（不必上船）。渔船仍在同格水上采集。地图把矿床放在 ``water`` 格上即可。 |

科技可用 ``effect bonus carry_capacity N`` 提高运载（如独轮车）。``gather_time_*`` 百分比加成在 continuous 下会换算为更快的有效速率；键名对应矿床 ``type_name``（如 ``gather_time_food_livestock`` 与 ``gather_time_food_carcass``），可把牧羊与打猎文明加成拆开，无需在引擎硬编码文明名。随机地图：``rmg_deposit 0`` 避免该矿床抢占资源槽默认关键字；``rmg_water 1`` 把矿床撒在水域内部。

采集加成的键名（自 1.5.1.8）
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

``effect bonus gather_time ...`` / ``effect bonus gather_qty ...`` 的键名可以写成三种写法，引擎按下面的顺序依次尝试：

| 写法 | 例子 | 适用场景 |
| --- | --- | --- |
| 矿床 / 建筑类型 | ``gather_time_goldmine`` | 只影响某一种矿床（不列颠的牧羊加成用这种） |
| 资源槽编号 | ``gather_time_resource1`` | 所有产出该资源槽的矿床 |
| 资源名 | ``gather_time_gold`` | 按资源种类（``gold`` / ``wood`` / ``food`` / ``stone``） |

**更具体的键优先**：针对矿床的加成优先于针对整个资源的加成。另外 ``gather_time``（不带后缀）等同于 ``all``，对所有资源生效。百分比值（``-13%``）表示采集时间缩短，引擎会换算成更高的实际速率；整数值为固定秒数。

**科技加成**与**文明时代加成**（``on_phase … gather_time_…``）可以用**同一个键** —— 采矿场科技与罗马的"全资源快 5%"都写成 ``resource1``。引擎把两者分开存放并**同时生效**：百分比相乘（-13% 的科技加上 -50% 的文明加成 = 采集时间减少 56.5%），因此谁都不会把对方悄悄覆盖掉。

资源名不是引擎写死的：规则文件用 ``parameters resource_names resource1 gold resource2 wood resource3 food resource4 stone`` 声明它们，引擎据此解析 ``gather_time_gold``。

属性界面显示的是**实际**采集速率：研究完采矿场科技后，"采集速率_金矿" 一行会从 0.38 变成 0.44 每秒，与实战中的真实速度一致。属性界面与实战模拟共用同一套加成解析（``soundrts/gather_rate.py``），所以写规则时不必再担心两处不一致。

市场机制（自 1.4.6.9）
~~~~~~~~~~~~~~~~~~~~~~

买卖、进贡、路线贸易由 ``parameters`` 与单位属性配置，**不写死**资源名或「只赚黄金」。完整字段表与示例见 `市场机制 <market-system.htm>`_。

要点：

- ``market_currency`` / ``market_commodities`` / ``market_menu_labels`` / 税率与 ``trade_*`` 路程参数写在 ``def parameters``。
- 建筑 ``is_market 1``；贸易单位 ``is_trade_unit 1``、``trade_hubs``、``trade_rewards``（可多个资源）。
- 命令：``market_buy`` / ``market_sell`` / ``tribute`` / ``trade``。
- 参考接法：``mods/aoe2/rules.txt``；玩家向：`市场与贸易 <../player/market-and-trade.htm>`_。

.. note::

   ``auto_production`` 与 ``manual_production`` 为两个独立开关，可同时为 ``1`` （如 ``gold_house``）。``auto_production`` 未写或为 ``0`` `` 不会``自动视为手动生产；需要手动命令时必须写 ``manual_production 1``。农田侧同理：``auto_cultivate`` / ``manual_cultivate`` 独立配置。

.. note::

   ``is_create`` 已废弃：不再生成地面 ``class resource`` 堆。请用 ``production_type`` （直接入库）、``is_gather`` （存入建筑）或 ``production_item`` （生成物品）。

``class resource`` 与 ``class deposit`` 相互独立。地图矿床::

    mineral_field 1500 a1    ; 矿物矿床，1500 储量
    geyser 1 e1              ; 瓦斯气泉（建造气矿后移除）

气矿建筑须建在指定矿床上::

    requires_deposit geyser
    is_buildable_anywhere 0

完整示例见 ``mods/starcraft/rules.txt`` 中的 ``sc_gas_building`` / ``assimilator``；玩家说明见 ``../player/starcraft-resources.htm``。属性界面（V）新增 需要矿床 （``requires_deposit``）；星际气矿靠工人 ``extraction_*`` 扣减 ``source_qty``，并可用 ``gather_slots`` 限制同时开采人数。

单位刷新（自 1.5.2.5 起）
-----------------------

在单位或建筑的定义里写 ``respawn_time <秒>``，让它被摧毁后重新出现 ——
就是 RPG 式的无限刷怪点::

    def footman
        respawn_time 20

单位会在**它倒下的那个格子**上，过 ``<秒>`` 后冒出一个**全新的**单位：
满血、没有残留的 buff，也不保留原来的等级与经验。``0``（默认值）表示永不刷新。

| 字段 | 默认 | 说明 |
| --- | --- | --- |
| ``respawn_time`` | ``0`` | 被摧毁的单位多少秒后在同一格子刷新。``0`` = 永不刷新 |

会刷新的单位**会让它的阵营保持"还活着"**：把这样一支部队全歼，游戏也不会
宣布那个电脑失败，因为它的单位马上就会回来。旧的英雄复活机制
（``is_revivable`` + ``revival_time``）也得到同样的保护 —— 正在等复活的
单位同样让它的阵营保持存活。

地图可以在 ``computer_only`` 行里用 ``respawn <类型> <秒>`` 按类型、按槽位
覆盖规则里的设置 —— 详见 ``mapmaking.rst``。
地图还可以用 ``respawn_group <秒>`` 让**整个势力**被打光之后整队回来（与逐类型的 ``respawn`` 互斥）—— 详见 ``mapmaking.rst``。


单位刷新（自 1.5.2.5 起）
-----------------------

在单位或建筑的定义里写 ``respawn_time <秒>``，让它被摧毁后重新出现 ——
就是 RPG 式的无限刷怪点::

    def footman
        respawn_time 20

单位会在**它倒下的那个格子**上，过 ``<秒>`` 后冒出一个**全新的**单位：
满血、没有残留的 buff，也不保留原来的等级与经验。``0``（默认值）表示永不刷新。

| 字段 | 默认 | 说明 |
| --- | --- | --- |
| ``respawn_time`` | ``0`` | 被摧毁的单位多少秒后在同一格子刷新。``0`` = 永不刷新 |

会刷新的单位**会让它的阵营保持"还活着"**：把这样一支部队全歼，游戏也不会
宣布那个电脑失败，因为它的单位马上就会回来。旧的英雄复活机制
（``is_revivable`` + ``revival_time``）也得到同样的保护 —— 正在等复活的
单位同样让它的阵营保持存活。

地图可以在 ``computer_only`` 行里用 ``respawn <类型> <秒>`` 按类型、按槽位
覆盖规则里的设置 —— 详见 ``mapmaking.rst``。

Heroes (since 1.4)
-------------------

任意 :strong:```rules.txt`` 均可定义英雄单位（基础规则、模组、战役包、联机地图包等）。在对战电脑、随机图、联机、战役等模式中均生效：杀敌获经验、按 ``xp_thresholds`` 升级、``is_revivable`` 复活、背包装备等。跨章存档（下一节 ``campaign_carryover``）才是仅单人战役的附加功能。

联机示例：``res/multi/td2/rules.txt`` 中的 ``hero`` / ``hero_knight`` 等。

::

    def hero
    class soldier
    global_count_limit 1
    is_revivable 1
    revival_time 10
    xp_thresholds 200 500 900
    hp_max_per_level 1000
    mdg_per_level 100
    resource_rewards 300
    xp_reward 100

``等级与经验（``level`` / ``xp`` / ``xp_thresholds`` / ``xp_threshold_growth``）``

| 字段 | 默认 | 说明 |
| --- | --- | --- |
| ``xp_thresholds`` | （空） | 升级所需累计经验列表。第 1 个值为升到 2 级（或从 0 级升到 1 级）的门槛；其后依次为 3 级、4 级…… |
| ``max_level`` | （无） | 英雄等级上限。与 ``xp_threshold_growth`` 配合时，加载规则时自动生成 ``max_level - 1`` 个门槛 |
| ``xp_threshold_growth`` | （无） | 按公式自动生成 ``xp_thresholds`` （见下表）。须同时写 ``max_level``；与手写 ``xp_thresholds`` 二选一（手写优先） |
| ``level`` | ``1`` | 开局等级。``\> 1`` 时按 ``*_per_level`` 逐级补全属性并解锁 ``level_skills`` |
| ``xp`` | ``0`` | 开局累计经验（可选） |
| ``level_up_heal_full`` | ``0`` | ``1`` = 每次升级后生命与法力回满；``0`` = 仅把 ``hp_max_per_level`` / ``mana_max_per_level`` 增量加到当前值（默认） |
| ``level_up_reset_xp`` | ``0`` | ``1`` = 每次升级后当前经验清零；``0`` = 保留累计经验（默认）。开启时 ``xp_thresholds`` 宜写每级所需经验，而非累计值 |

- 最高等级 = ``len(xp_thresholds) + 1`` （例如 9 个阈值 → 最高 10 级）。
- 选中单位时（Tab 状态）：定义了 ``xp_thresholds`` 的英雄始终播报等级（含 1 级、0 级）；经验显示为 ``当前经验/下一级门槛`` （0 级时下一级门槛为 ``xp_thresholds`` 第 1 项）。
- 仅写 ``xp_thresholds`` （或 ``xp_threshold_growth`` 展开后）且不写 ``level`` → 默认 1 级 开局；写 ``level 0`` 可从 0 级成长。

:strong:```xp_threshold_growth`` 曲线类型`` （第 ``i`` 个门槛，``i`` 从 0 起，对应升到 2 级、3 级……）

| 类型 | 写法 | 公式 |
| --- | --- | --- |
| 线性 | ``linear BASE STEP`` | ``BASE + STEP × i`` |
| 二次 | ``quadratic BASE A B`` | ``BASE + A×i + B×i²`` |
| 多项式 | ``polynomial c0 c1 c2 …`` | ``c0 + c1×i + c2×i² + …`` |
| 几何 | ``geometric FIRST RATIO`` | ``FIRST × RATIO^i`` （``RATIO`` 可写小数，如 ``1.08``） |

示例（100 级英雄，线性累计经验）::

    def long_hero
    class soldier
    max_level 100
    xp_threshold_growth linear 100 50
    hp_max_per_level 30
    mdg_per_level 2

示例（雷纳式二次曲线，等价于 ``40 90 160 250 …``）::

    def raynor_curve
    class soldier
    max_level 10
    xp_threshold_growth quadratic 40 40 10
    hp_max_per_level 30

示例子类型只改等级上限（继承父 def 的 ``xp_threshold_growth``）::

    def base_hero
    class soldier
    max_level 100
    xp_threshold_growth linear 100 50

    def short_campaign_hero
    is_a base_hero
    max_level 20

示例（0 级开局、手写多级阈值）::

    def raynor
    is_a footman
    xp_thresholds 40 90 160 250 360 490 640 810 1000
    hp_max_per_level 30
    mdg_per_level 2
    level 0

示例（升级回满生命/法力）::

    def raynor
    is_a footman
    xp_thresholds 40 90 160
    hp_max_per_level 30
    level_up_heal_full 1

示例（3 级开局，带初始经验）::

    def veteran_hero
    is_a knight
    xp_thresholds 200 500 900
    hp_max_per_level 20
    level 3
    xp 500

战役跨章英雄携带（规则驱动）
--------------------------------

在上一节已定义的英雄 def 上再加 ``campaign_carryover 1``\ 。仅 单人战役在通关时把进度写入 ``user/campaigns.ini``\ ，下一关开局自动恢复（失败重打不覆盖）。合作战役不支持。

::

    def my_hero
    is_a knight
    campaign_carryover 1
    campaign_carryover_id my_hero
    campaign_carryover_stats 1
    campaign_carryover_inventory 1
    inventory_capacity 8

| 字段 | 默认 | 说明 |
| --- | --- | --- |
| ``campaign_carryover`` | ``0`` | ``1`` = 启用跨章存档 |
| ``campaign_carryover_id`` | def 名 | 存档键 ``hero_\<id\>\_xp`` / ``\_level`` / ``\_inventory`` |
| ``campaign_carryover_stats`` | ``1`` | 等级与经验 |
| ``campaign_carryover_inventory`` | ``1`` | 背包物品 |

子版本（``raynor7 is_a … raynor``）共用父类型存档键。只带经验：``campaign_carryover_inventory 0``\ ；只带背包：``campaign_carryover_stats 0``\ ；完全不跨章：不写 ``campaign_carryover 1``\ 。

``campaign.txt`` 可选 ``hero_min_level 13:2 16:3 …`` 指定进入某章后的最低等级。

与 ``campaign_flag`` / ``add_inventory_item`` 独立：剧情信物、结盟等仍用地图触发器。详见 ``mod/战役跨章英雄携带说明.htm``\ 。

运输容器（自 1.4.4.9 起字段重命名；旧名仍兼容）
------------------------------------------------

带 ``transport_capacity`` 的单位/建筑可作为运输容器。相关属性：

| 字段 | 作用 | 示例 |
| --- | --- | --- |
| ``passenger_attack_types`` | 容器内可攻击外部目标的单位类型 | ``passenger_attack_types archer knight`` 或 ``all`` |
| ``load_bonus`` | 每装载 1 名单位 → **容器**获得属性 | ``load_bonus speed 0.5 mdg 2`` |
| ``passenger_bonus`` | 进入容器后 → **乘客**获得属性（卸载回滚） | ``passenger_bonus rdg_range 1 mdg 2`` |

完整示例::

    def flyingmachine
    class soldier
    transport_capacity 8
    passenger_attack_types knight archer
    load_bonus speed 0.5
    passenger_bonus rdg_range 1

    def wall
    class building
    transport_capacity 4
    passenger_attack_types archer catapult
    passenger_bonus mdg 2

- 未写 ``passenger_attack_types`` 时，容器内单位默认不能攻击外部目标。
- ``load_bonus`` 与 ``passenger_bonus`` 可叠加使用。

格子占地（``space``，自 1.4.5.8 起）
------------------------------------

``space`` 为精度属性（可写小数），表示单位在同层（空/地/水）占一格地图的**抽象容量**。
容量与地图 ``square_width`` 同单位。不改变物理碰撞大小。

| 设置 | 效果 |
| --- | --- |
| ``space 0``（默认） | 不占抽象容量（兼容旧行为，该层容量视为无限） |
| ``square_width 12`` 下 ``space 1`` | 占用大小 12 中的 1（最多 12） |
| ``square_width 12`` 下 ``space 0.5`` | 最多 24 |
| ``square_width 12`` 下 ``space 12`` | 单独占满该格 |
| ``space`` > ``square_width`` | 无法进入该格 |

``square_width`` 就是每格大小（如 a1）。``space`` 与之同单位，仅作抽象容量记账。
容量**按同盟分别累计**（各方上限均为 ``square_width``）；敌军占用不占己方名额。同盟共享同一份名额。
本方名额已满时，无法再进入，也无法在此训练出新单位（语音 ``not_enough_space`` / 「空间不足」）。
空/地/水分层独立：地面占满不影响空中单位。

示例::

    def peasant
    class worker
    space 1

    def siege_engine
    class soldier
    space 4

地图侧见 ``mod/mapmaking.rst`` 中的 ``square_width``。

Items (since 1.4.1.3)
----------------------

::

    def magic_sword
    class item
    consume_on_pickup 0
    buffs power_buff
    resource_rewards resource1 50

``is_loot 1`` 在携带者死亡时掉落该物品。

``item_decay <秒>`` 物品掉在地上后多久自动消失（``0`` = 永不消失，默认）。计时**只在物品待在地上时**走：捡进背包就停止计时，重新掉到地上时重新计时。例::

    def magic_sword
    class item
    item_decay 300

.. note::
   **帝国 2 的 ``relic`` 故意没有设 ``item_decay``** —— 战役关卡会把圣物当作必需目标，物品一旦到期消失战役就通不过。自定义 mod 里请自行确认物品是否会被当成关卡目标。

``deposit_decay <秒>`` 矿床 / 狩猎尸体生成后多久自动消失（``0`` = 永不消失，默认）。狩猎动物（鹿 / 羊 / 野猪）被杀死后留下的可开采尸体就是这个类型。例::

    def food_carcass
    class deposit
    deposit_decay 120

.. note::
   普通地图矿床（金矿、树林等）不要设 ``deposit_decay`` —— 它们是地图资源，不是临时尸体。

``物品音效（``style.txt``，自 1.4.4.6 起支持使用音效）``

| 时机 | 物品 ``style.txt`` | 单位 ``style.txt`` | 全局默认（``def thing``） |
| 拾取 | ``on_pickup`` | ``pickup_\<物品type\>`` | ``pickup`` |
| 丢弃 | ``on_drop`` | ``drop_\<物品type\>`` | ``drop`` |
| 使用 | ``use`` / ``on_use`` | ``use_\<物品type\>`` | ``item_used`` |

物品上（``use`` 与 ``on_use`` 等价；多个 ID 随机播放）::

    def zhuiri_jianfa_book
    title 7754
    pickup 1506
    use 1506

单位上::

    def raynor
    use_zhuiri_jianfa_book 1506

全局默认::

    def thing
    item_used 1194 1195 1196

继承链（``is_a``）与 ``on_pickup`` / ``on_drop`` 相同：子类型可覆盖父类型音效。

背包与可装备物品（自 1.4.3.1 起）
----------------------------------

单位需要 ``inventory_capacity``\ > 0 才能持有物品。每件物品占一格（``transport_volume``\ 已定义，但当前容量按物品件数 计算，与 ``transport_volume``\ 无关）。

背包物品被动产出（规则驱动）
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

物品可写 ``inventory_production_rates``\ （与建筑 ``production_rates`` 相同：每秒各资源数量，经 PRECISION 缩放）。宿主单位须 ``apply_inventory_production 1``\ 才会在 ``slow_update`` 中结算；引擎不按 type_name 特判「圣物/修道院」。

::

    def relic
    class item
    inventory_production_rates 0.5 0 0 0

    def monastery
    class building
    inventory_capacity 10
    receive_items 1
    accepted_items relic
    accept_from self
    accept_givers monk
    apply_inventory_production 1

持有全部 ``inventory_victory 1`` 物品时，``parameters`` 的 ``inventory_victory_time`` （秒；0=关闭）启动与奇观相同的倒计时胜利。阵营可写 ``team_inventory_production_bonus_pct 33`` （阿兹特克团队圣物金）或 ``inventory_production_bonus_pct``。

研究叠生命（规则驱动，阿兹特克僧侣）
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

升级写 ``research_stack_hp 1``；阵营写 ``research_stack_hp_bonus 5 monk``。每完成一项带标志的科技，对匹配单位 ``effect bonus hp`` 一次，并写入 ``_phase_bonus_pool`` 供后续新兵继承。引擎不按科技名硬编码。

两套装备系统

内置武器 / 内置护甲（传统）：

::

    def footman
    weapons sword          ; class weapon 类型
    armor footman_armor    ; class armor 类型

- 武器走 ``class weapon``\ 系统，护甲走 ``class armor``\ 系统。
- 不会自动出现在背包里。
- 在装备栏中显示为「内置武器 / 内置护甲」，不能通过界面装备、卸下或丢弃。

背包物品装备（同型模型）：同一 ``type_name``\ 可定义为 ``class item``\ ，并加上：

::

    def sword
    class item
    equippable_as_weapon 1
    mdg 3.5
    mdg_bonus 2.5
    mdg_cd 1.5
    mdg_range 1
    transport_volume 1
    can_use_tech melee_weapon

    def footman_armor
    class item
    equippable_as_armor 1
    mdf 0.5
    mdf_bonus 1
    rdf_bonus 1
    can_use_tech melee_armor

物品进入单位 ``inventory``\ 后，可通过背包或装备栏装备；数值（``mdg``\ 、``mdf``\ 等）在装备时套用到单位身上，卸下后还原。

装备切换规则

当单位同时配置了内置装备与 item 装备 时：

- 内置装备始终优先出厂装备；item 装备进入背包。
- ``spawn_weapons_equipped 1``\ （默认）时：item 出厂武器留在背包且无法手动装备；``spawn_weapons_equipped 0``\ 时允许手动装备。
- 内置装备只能与内置装备切换；item 装备只能与 item 装备切换；二者 不能互相切换。
- 护甲逻辑相同，由 ``spawn_armor_equipped``\ 控制 item 护甲是否出厂穿戴；内置护甲已启用时无法穿戴 item 护甲。

若单位仅有 item 装备 （无内置武器/护甲），则 ``spawn_weapons_equipped``\ / ``spawn_armor_equipped``\ 仍控制是否出厂静默装备（默认装备）。

出厂装备自动入背包

单位生成时，引擎会检查 rules 中的出厂配置：

- ``weapons \<名称\>``\ ：若同名类型为 ``class item``\ 且 ``equippable_as_weapon 1``\ ，则创建物品实例 → 放入背包；若无内置武器且 ``spawn_weapons_equipped 1``\ ，则静默装备。
- ``armor \<名称\>``\ ：若同名类型为 ``class item``\ 且 ``equippable_as_armor 1``\ ，同理；若无内置护甲且 ``spawn_armor_equipped 1``\ ，则静默穿戴。

::

    def footman
    weapons sword
    armor footman_armor
    inventory_capacity 2

在 ``sword``\ 与 ``footman_armor``\ 均定义为可装备 item 时，训练出的步兵会背包中有剑和鳞甲各一件，且出厂即已装备（默认 ``spawn_weapons_equipped 1``\ 、``spawn_armor_equipped 1``\ ）。

出厂是否静默装备（仅背包 item）：

::

    spawn_weapons_equipped 0/1   ; 无内置武器时：控制 class item 出厂武器是否静默装备（默认 1）
                                 ; 有内置武器时：1=item 武器留背包且不装备，0=允许手动装备 item 武器
    spawn_armor_equipped 0/1     ; 无内置护甲时：控制 class item 出厂护甲是否静默穿戴（默认 1）
                                 ; 有内置护甲时：1=item 护甲留背包且不穿戴，0=允许手动穿戴 item 护甲
    ; 内置 class weapon / class armor 不受上述 flag 影响，始终出厂生效

混合配置（弓箭手）：

::

    def archer
    weapons bow sword

- ``bow``\ 为 ``class weapon``\ → 内置武器，不入背包，始终出厂装备。
- ``sword``\ 为 ``class item``\ + ``equippable_as_weapon 1``\ → 入背包。
- 默认 ``spawn_weapons_equipped 1``\ 时：弓已装备，剑留在背包且无法装备；只能在内置武器之间切换。
- 仅当 ``spawn_weapons_equipped 0``\ 时，剑可手动装备；装备后只能在 item 武器之间切换，不能与弓直接切换。

若希望弓为主武器、剑作备用且允许玩家手动装备：

::

    def archer
    weapons bow sword
    spawn_weapons_equipped 0
    inventory_capacity 3

此时 bow 仍会自动装备，sword 在背包中待玩家手动装备。

前提：``inventory_capacity``\ 必须 > 0；出厂武器、护甲各占一件，容量需足够。

地图作者配置清单

仅内置装备（不可卸下）：

::

    def my_unit
    weapons short_sword
    armor light_armor
    ; 不设置 inventory_capacity，或设为 0

可拾取、可装备、可卸下的装备：

1. 定义 item 并写上战斗数值与标志位。
2. 单位开启库存并声明出厂武器：``inventory_capacity 2``\ 、``weapons my_sword``\ 。
3. 在 ``res/ui/style.txt``\ 中配置 ``title``\ 、``intro``\ ，供读屏使用。

地面放置物品：地图中放置 ``class item``\ 类型；单位靠近后 ``pickup``\ 拾取。

消耗品：

::

    def health_potion
    class item
    buffs heal

在背包中按 Enter 使用（``use_item``\ ），不能在装备栏中当作武器/护甲装备。使用成功后才播放 ``use`` / ``on_use`` 音效；普通消耗品朗读「物品名，已使用」。

技能书（永久学会技能，使用后消耗）::

    def zhuiri_jianfa_book
    class item
    skills skill_zhuiri_jianfa
    learn_level 10
    transport_volume 1

- ``learn_level`` / ``learn_level_skills``：从背包使用时的最低等级（与单位 ``learn_level_skills`` 取较高门槛）。
- 单位 ``level_skills``：升级时自动学会（与技能书独立；勿与同一技能重复配置，否则使用时会提示 ``skill_already_known`` 且不消耗书籍）。
- 拾取时若设置了 ``learn_level``\ / ``learn_level_skills``\ ，不会自动学会，须进背包后按 Enter 使用。
- 成功：播放使用音效 + 朗读「技能名，已学会」（``messages`` → ``skill_learned``）；失败：``order_impossible`` + ``skill_level_too_low`` / ``skill_already_known`` 等消息。

带使用地点的宝箱（``use_square`` + ``resource_rewards``\ ）::

    def mystery_treasure
    class item
    use_square b2
    resource_rewards resource1 150

须站在指定方格（地图 ``square_name`` 别名）上，在背包中使用后才发放资源。

服务端指令（也可在触发器 ``order`` 动作中使用）：``equip_weapon``\ 、``unequip_weapon``\ 、``equip_armor``\ 、``unequip_armor``\ 、``use_item``\ 、``drop``\ 。

单位默认行为（自 1.4.3.1 起）
------------------------------

地图/模组作者可在 ``rules.txt``\ 中按单位类型配置开局时的默认行为状态：

- ``ai_mode``\ ：``offensive`` / ``defensive`` / ``guard`` / ``chase``\ 。默认：兵种 ``offensive``\ ，工人 ``defensive``\ 。作用于作战单位。``chase`` 锁定敌人后保持 ``AttackAction`` 跨格跟随（不下自动 ``go``）；``offensive`` / ``guard`` 仍受出生 ``position_to_hold`` 限制，直到命令 ``stop()``；``defensive`` / ``chase`` 不受限。
- ``auto_gather``\ ：``1`` / ``0``\ 。默认 ``1``\ 。仅工人。
- ``auto_repair``\ ：``1`` / ``0``\ 。默认 ``1``\ 。仅工人。
- ``auto_explore``\ ：``1`` / ``0``\ 。默认 ``0``\ 。可移动单位。
- ``can_auto_explore``\ ：``1`` / ``0``\ 。默认 ``0``\ 。命令菜单是否提供自动探索开关。
- ``no_number``\ （自 1.4.3.2 起）：``1`` / ``0``\ 。默认 ``0``\ （始终报序号，如「农民1在 a1」）。设为 ``1`` 时：同类型仅 1 个存活不报序号（「关羽在 a1」），2 个及以上才报「关羽1」「关羽2」；编组摘要亦同（「你控制了关羽和2护卫骑士」）。适合英雄、将领等特殊单位。

``auto_explore``\ 与 ``can_auto_explore``\ 的区别：

- ``auto_explore``\ 决定单位开局是否处于自动探索状态。
- ``can_auto_explore``\ 决定玩家能否在该单位的命令菜单里看到「启用/禁用自动探索」选项。

AI 模式（``ai_mode``\ ）

| 取值 | 名称 | 行为 |
| offensive | 进攻 | 主动攻击当前格子里的敌人 |
| defensive | 防御 | 战力不利时撤退；占优时才交战 |
| guard | 站岗 | 不主动出击，原地驻守 |
| chase | 追击 | 保持攻击动作跨格跟随敌人（不下自动 ``go``）；不受 ``position_to_hold`` 限制 |

``ai_mode patrol``\ 无效——巡逻（patrol）是需要路线目标的命令，不是一种 AI 模式。中立电脑（``computer_only ... neutral``\ ）的单位仍会被引擎强制设为 guard + 反击。

玩家单位在 ``offensive``\ / ``defensive``\ / ``chase``\ 模式下不会主动攻击 中立单位，防御模式也不会因中立者而撤退；对**所有中立单位**默认命令是 ``go``（只移动 / 靠近）；要攻击中立须下达 强制攻击命令 （``imperative``\ ，例如 Ctrl+退格，或选 ``go`` 后 Ctrl+回车）。已归属的 ``is_huntable`` 默认仍可 ``attack``（屠宰）。

自动采集 / 自动修理

- ``auto_gather 1``\ ：工人空闲且附近有可采集资源点 + 对应仓库时，自动前往采集。
- ``auto_repair 1``\ ：工人空闲且同格有受损友方可修理单位时，自动修理（需 ``can_repair 1``\ ）。
- ``can_herd 1``\ ：工人可驱赶 ``herdable`` 动物（如羊）；默认 ``0``\ ，须在单位定义中显式开启。
- ``can_capture``\ ：``1`` / ``0``\ 。默认 ``1``\ 。有 ``attack`` 技能的单位；控制右键 ``capture_hp_threshold 100`` 敌方目标时是否默认 占领 （``capture`` 命令）。``0`` 时改为普通攻击/移动，AI 也不会对该目标走接触即占领逻辑。详见下文「占领与默认占领命令」。

狩猎系统（帝国时代式）

详见 ``../player/hunting.htm``\ 。概要：

- 对中立单位（含可狩猎动物）默认命令是 ``go``（靠近 / 归属）；要攻击须强制命令（Ctrl+退格，或选 ``go`` 后 Ctrl+回车）。已归属的 ``is_huntable`` 默认仍是 ``attack``。
- 村民强制攻击 ``is_huntable`` 动物可造成伤害并生成 ``food_deposit``（如 ``food_carcass``，aoe2 畜牧可用 ``food_livestock``），攻击命令完成且不误播 ``order_impossible``。
- 动物属性：``is_huntable``、``flee_on_hit``、``agro_on_sight``、``pursue_attacker``、``herdable``、``claimable``、``claim_range``、``food_deposit``、``food_deposit_qty``、``no_number``。
- 地图放置：``computer_only 0 0 neutral \<方格\> \<数量\> deer``；随机地图会自动生成野生动物。
- 语音标识：配置了 ``is_huntable`` / ``herdable`` 的单位播报为「鹿 , 动物」，`` 不是`` 「中立 , NPC」。Ctrl+Shift+F4 切到仅含野生动物的玩家时播报「你是动物」。剧情 NPC（``quest_npc`` 等）仍播报「中立 , NPC」。
- 外交隔离：仅含野生动物的 ``computer_only`` 槽位（如 ``deer`` / ``sheep`` / 自定义 ``tiger``）不进 ``ai`` 联盟，不与玩家、敌对 creep、其它动物群结盟；混编槽位除外。详见 ``../player/hunting.htm`` §3.1。
- 科技 ``hunting_techniques``：提升尸体与浆果采集效率。
- 牧羊 / 打猎分开加速：不同 ``food_deposit`` + ``gather_time_<矿床>``（aoe2：不列颠 ``food_livestock``，蒙古 ``food_carcass``）。规则驱动，不硬编码文明名。
- ``pursue_attacker 1``：反击后跨格追击攻击者（帝国 2 式拖野猪到城镇中心）。鹿/羊用 ``flee_on_hit`` 逃跑。
- ``agro_on_sight``：默认 ``1``。``0`` 时 ``guard`` 即使开了 ``formations 1`` 也不站岗开火，只对 ``last_attacker`` 反击，且不受友军连坐（帝国 2 决定版野猪）。掠食者写 ``1`` 或不写。
- ``pursue_leash_range N``：与追击目标距离超过 N 毫米则脱仇（``0``=不限制）。野猪用 ``48000``（约 4 格），脱仇后忘仇并走回出生点。
- ``claimable 1``：中立期间被任意非中立单位靠近即归属（帝国 2 领羊）；与 ``can_herd`` / ``herdable`` 驱赶独立。
- 草场 / 刷单位建筑：``spawns_unit``、``larva_spawn_time``、``larva_cap``，可选 ``spawn_player_cap`` / ``spawn_immediate``（aoe2 蒙古 ``pasture``：无磨坊，需城镇中心，可存食物）。

自动探索

- ``can_auto_explore 1``\ ：该单位命令菜单里提供「启用/禁用自动探索」选项；只配置了的单位才会出现。
- ``auto_explore 1``\ ：该单位开局即自动探索——空闲时自动走向未探明区域；发现敌人后按 ``ai_mode``\ 交战。
- 其它命令会立刻顶掉正在执行的普通探索（回车启用）；Ctrl+回车启用则为强制探索，普通命令排在后面。开关仍开着。命令完成、单位再次空闲时自动恢复探索。
- 「禁用自动探索」在单位当前正处于自动探索状态时就会出现（即便没配 ``can_auto_explore``\ ）。

综合示例::

    def peasant
    class worker
    auto_gather 1
    auto_repair 0
    ai_mode defensive

    def knight
    class soldier
    auto_explore 1
    can_auto_explore 1
    ai_mode guard

狩猎动物示例::

    def deer
    class soldier
    is_huntable 1
    agro_on_sight 0
    flee_on_hit 1
    food_deposit food_carcass
    food_deposit_qty 35
    no_number 1
    ai_mode guard

给 NPC 物品（自 1.4.3.1 起）
------------------------------

give 指令——将背包中的物品交给另一单位：

::

    give <目标单位id>            ; 交出库存第一件
    give <目标单位id> <物品>     ; 指定 type_name 或物品 id

npc_has_item 触发器条件：

::

    (npc_has_item <NPC选择符> <物品type_name> [所在方格])

判定：目标单位的 ``received_items``\ 含有该物品类型，或其当前库存里仍持有该类型物品。可选方格参数用于区分多个同名 NPC。

目标字段（须全部通过）：

- ``receive_items``\ ：``1`` / ``0``\ 。总开关；默认 ``0``\ （不接收）。
- ``accepted_items``\ ：物品 type_name 列表。白名单；留空 = 接收任意物品。
- ``accept_from``\ ：``self``/``ally``/``neutral``/``enemy``\ 列表。留空 = 不限关系。

关系（``accept_from``\ ）按 self > ally > neutral > enemy 优先级实时计算。

示例——只有盟友骑士接收 ``knight_lance``::

    def knight
    receive_items 1
    accepted_items knight_lance
    accept_from ally

示例——只有中立农民接收 ``pickaxe``::

    def quest_peasant
    receive_items 1
    accepted_items pickaxe
    accept_from neutral

内置示例 NPC：``quest_npc``\ （``res/rules.txt``\ ，``receive_items 1``\ + ``inventory_capacity 5``\ ）。

交付会在目标上记录 ``received_items``\ ，供触发器检查。物品在接收时像 ``pickup``\ 一样应用 ``skills`` / ``buffs``\ 。脚本交付不受目标 ``inventory_capacity``\ 限制。联机示例：``res/multi/give_demo.txt``\ ；战役关系示例见 ``The Legend of Raynor`` 第 14–16 章（``res/single/The Legend of Raynor/14.txt``\ 、``15.txt``\ 、``16.txt``\ ）。

建造场、附属建筑与起飞重组（星际争霸式，``mods/starcraft``）
--------------------------------------------------------------

引擎自 1.4.x 起支持 建造场（build field）、 工人施工模式、 人族附属与 起飞重组。
完整示例见 ``mods/starcraft/rules.txt``\ ；玩家向说明：

- 人族附属：``../player/starcraft-terran.htm``
- 异虫菌毯与女王肿瘤：``../player/starcraft-zerg-creep.htm``

建造场（神族灵能场 / 异虫菌毯等）
>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>

| 属性 | 说明 |
| --- | --- |
| ``provides_build_field \<名称\>`` | 该单位/建筑为周围格提供建造场标记（如 ``psi``\ 、``creep``\ ） |
| ``requires_build_field \<名称\>`` | 需要指定建造场才能放置/施工；``0`` 表示豁免（如主基地、水晶塔、吸收塔；光子炮**需要**灵能场） |
| ``build_field_radius \<格数\>`` | 提供建造场的半径（沿主方格 BFS 计格；与 ``build_field_radius_m`` 二选一） |
| ``build_field_radius_m \<米\>`` | 供能半径（米，与 ``rdg_range`` 同尺度）；按提供者 `` (x,y)`` 到目标点的距离判定 |
| ``build_field_persists 1`` | 提供者被毁后，已标记的格子仍保留建造场（异虫菌毯） |
| ``build_field_spreads 1`` | 每秒向相邻格蔓延一层建造场标记 |
| ``build_field_spread_squares N`` | 每次 tick 蔓延的层数（默认随 ``build_field_spreads`` 为 1） |
| ``requires_build_field_on_square 1`` | 目标整格 须带建造场标记（异虫）；否则只需格内有实时供能即可（神族） |
| ``loses_power_without_field 1`` | 失去实时建造场时断电：停工、停训练、停供能（神族建筑） |

:strong:```build_field_radius`` 与 ``build_field_radius_m``

每个提供者只应设置一种 半径，另一种保持 0 （默认）。

| 属性 | 范围计算方式 | 典型用途 |
| --- | --- | --- |
| ``build_field_radius`` | 从提供者主方格 出发的 BFS 格数（离散铺格） | 旧式按格菌毯 |
| ``build_field_radius_m`` | 从提供者 (x, y) 的欧氏距离（米） | 神族灵能链（类似 SC2）；星际 mod 主巢/菌毯肿瘤 |

一格地图宽度约 12 米 （``square_width 12``）。星际 mod 示例：主基地 18 m、水晶塔 12 m、主巢 12 m、菌毯肿瘤 4 m。

实时供能 vs 格标记

- 实时供能（live） — 当前仍存在的提供者正在覆盖的范围（米制：点落在圆内；格制：从 ``place`` BFS）。
- 格标记（marked） — 注册时绘制、或每秒蔓延写入的持久方格集合。

``has_build_field_on_square`` 接受 实时或标记 任一满足即可。异虫 ``requires_build_field_on_square 1`` 只认`` 标记格`` （主巢旁实时菌毯尚未蔓延标记时不能建造）。

当 ``build_field_persists 1`` 或 ``build_field_spreads 1`` 时，米制半径 提供者也会绘制格标记 （主巢仅写 ``build_field_radius_m`` 时仍能供异虫判定建造）。

女王菌毯肿瘤 （``mods/starcraft``）：召唤类技能在目标格放置 ``creep_tumor`` 建筑。技能属性：

| 属性 | 说明 |
| --- | --- |
| ``summon_requires_build_field \<名称\>`` | 目标格须有此建造场（实时或标记均可） |
| ``summon_requires_marked_field 1`` | 目标格须为已标记 菌毯（肿瘤 延伸；女王  生成 不写此项） |

测试图：``mods/starcraft/multi/zerg_creep_tumor_test.txt``。玩家说明：``../player/starcraft-zerg-creep.htm``。

神族示例 （``protoss_building``\ ）::

    requires_build_field psi
    is_buildable_anywhere 1
    self_constructs 1
    loses_power_without_field 1

主基地 ``requires_build_field 0`` + ``provides_build_field psi``\ ；水晶塔 ``requires_build_field 0`` （可在场外开荒，自己供能）；传送门等神族建筑依赖灵能场；光子炮须在灵能场内建造，断电不能攻击（``loses_power_without_field``）。
星际模组示例：``build_field_radius_m 18`` （主基地）、``12`` （水晶塔）；一格地图宽度约 12 米。

异虫示例 （``zerg_building``\ ）::

    requires_build_field creep
    requires_build_field_on_square 1
    is_buildable_anywhere 1
    self_constructs 1

主巢 ``provides_build_field creep`` + ``build_field_radius_m 12`` + ``build_field_persists 1`` + ``build_field_spreads 1``\ ；女王 生成菌毯肿瘤/ 肿瘤  延伸 见 ``../player/starcraft-zerg-creep.htm``\ 。

UI 语音：在 ``ui/style.txt`` 定义 ``def build_field_\<名称\>`` + ``title \<TTS编号\>``\ ；可选 ``noise repeat N \<音效\>``\ 。进入可见格时会播报场类型；无法建造时播报「不能建在那里」+ 场名。

矿床与气矿（``requires_deposit`` / ``is_an_extractor``）
>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>

| 属性 | 说明 |
| --- | --- |
| ``requires_deposit \<类型\>`` | 只能建在地图矿床对象上（如 ``geyser``）；完工后移除该矿床 |
| ``is_buildable_anywhere 0`` | 与 ``requires_deposit`` 配合，禁止建在建造用地上 |
| ``is_an_extractor 1`` | 完工时把矿床储量转入建筑 ``source_qty``；工人采集时从中扣减 |
| ``deposit_volume N`` | 矿床默认储量（地图写标记量 ``1`` 时采用） |
| ``depleted_production_qty N`` | ``source_qty`` 归零后的每趟产量（``0`` = 停止；星际气矿用 ``2``） |
| ``gather_slots N`` | 同时开采该点的工人上限；``0`` = 不限制。星际气矿用 ``3``（第 4 个起等待） |

气矿模板 ``sc_gas_building``（星际 1 风格）使用 ``is_an_extractor`` + 工人行程采集（``auto_production 0``）+ ``extraction_qty`` / ``depleted_production_qty`` + ``gather_slots 3``\ 。
工人 ``can_gather`` 须包含气矿建筑类型名（如 ``assimilator``），而非 ``geyser`` 矿床本身。资源类型用 ``resource_type``。
玩家操作：每个气矿挂 **3** 个工人效率最佳；多派仍可出气，但不会明显更快。

单位生成点（``spawns_unit``）
>>>>>>>>>>>>>>>>>>>>>>>>>>>>

任意建筑都可自动生成单位（星际主巢产幼虫只是一例）::

    spawns_unit larva
    larva_cap 3
    larva_spawn_time 15

| 属性 | 说明 |
| --- | --- |
| ``spawns_unit \<类型\>`` | 在本建筑同格自动生成该类型单位 |
| ``larva_cap N`` | 同格、同玩家已生成单位上限 |
| ``larva_spawn_time N`` | 生成间隔（秒） |
| ``morph_as_train 1`` | 变形按目标单位训练成本/时间计费（幼虫变虫族单位） |

默认（如星际主巢）：建成时填满至 ``larva_cap``，之后按间隔补员。若设 ``spawn_immediate 1``（如 aoe2 草场）：建成时只刷 **1** 只，再按间隔补到 ``larva_cap``。同格生成宿主上的 ``time_cost`` 百分比 buff（如注卵）会加速由其 ``spawns_unit`` 生成的单位变形。仅设 ``larva_cap`` 不写 ``spawns_unit`` 时，兼容默认生成 ``larva``。

工人施工模式
>>>>>>>>>>>>

| ``build_mode`` | 行为 |
| --- | --- |
| ``assisted`` | 默认：工人协助施工直至完工（人族 SCV） |
| ``place_and_leave`` | 放置工地后离开，建筑 ``self_constructs 1`` 自行完工（神族探机） |
| ``sacrifice`` | 工人被消耗，建筑立即开始施工（异虫工蜂） |

相关属性：

- ``self_constructs 1`` — 无需工人持续建造（可与 ``place_and_leave`` 配合）
- ``build_sacrifices_worker 1`` — 强制消耗工人（等价于 sacrifice 模式）
- ``is_buildable_anywhere 1`` — 可在任意已满足建造场条件的格内选点，不单独占用 ``class building_land`` 对象（神族/异虫/飞行人族）

人族附属建筑（addon）
>>>>>>>>>>>>>>>>>>>>>

| 属性 | 说明 |
| --- | --- |
| ``can_have_addon \<类型列表\>`` | 宿主（兵营/工厂/星港）可挂的附件 |
| ``addon_max N`` | 宿主最多挂载数量（默认 1） |
| ``is_addon 1`` | 标记附属建筑（Tech Lab、Reactor） |
| ``addon_host_types \<宿主列表\>`` | 附件可挂在哪些宿主上 |
| ``addon_grants_train_\<宿主\> \<单位\>`` | 挂接后为该宿主增加训练项（如 ``addon_grants_train_factory tank``\ ） |
| ``addon_grants_research \<科技\>`` | 挂接后增加研究项 |
| ``addon_grants_train \<单位\>`` | 为任意兼容宿主增加训练（通用写法） |
| ``addon_train_multiplier N`` | Reactor：训练数量倍率（2 = 双产） |
| ``addon_offset_x \<值\>`` | 附件相对宿主东侧偏移（默认 3.5 格 = 3500 内部单位） |

附件在宿主侧面插槽自行建造（``self_constructs 1``\ ），不单独占用建造用地。建造时选中已有宿主，不要点空地。

起飞与重组（lift-off / recombine）
>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>

| 属性 | 说明 |
| --- | --- |
| ``can_change_to \<飞行形态\>`` | 地面宿主可变形起飞 |
| ``ground_form \<地面形态\>`` | 飞行形态的落地目标（如 ``flying_factory`` → ``factory``\ ） |
| ``change_time \<秒\>`` | 变形耗时（``change_to`` 专用，不耗资源/人口） |

星际 mod 地图默认刷 **空地**（``build_site``），见 ``nb_build_site_by_square`` / ``building_land build_site`` （``mod/mapmaking.rst``\ ）。

起飞：地面人族建筑 → 飞行形态；附件 detach 留在原格；原位置恢复**该建筑建造时占用的建造用地类型**（星际为 ``build_site``）。仅当建筑未保存用地引用时，才用地图 ``building_land`` 或 ``nb_<type>_by_square`` 推断的类型。

降落：飞行形态 ``change_to`` 回地面；须消耗同格一块 ``class building_land`` 对象（引擎内部仍称 meadow，见 ``find_meadow_near_xy``\ ）。

重组 （接管孤立 Tech Lab）：

1. Tab 科技实验室→ 退格 go（目标改飞向宿主降落插槽，实验室西侧约 3.5 格）
2. 变形落地 → 插槽对齐时 ``try_reattach_orphan_addons`` 自动挂接

建造用地 vs 插槽 （两套独立判定）：

- 建造用地：降落许可；``find_meadow_near_xy`` 选最近 ``class building_land`` 消耗
- 插槽：``tech_lab.x ≈ factory.x + addon_offset_x`` （曼哈顿距离 ≤ 约 2.5 格）才对接

落在自己起飞用地 仅普通降落，不对接；落错格且同格仍有可对接附件时会播报 TTS ``addon_reattach_failed`` （7350）。

操作速查

| 目的 | Tab 目标 |
| --- | --- |
| 落回起飞点 | 该建筑起飞留下的建造用地（星际为空地） |
| 接管孤立 Tech Lab | 科技实验室 （非建造用地） |

测试地图：``terran_addon_test``\ 、``terran_recombine_test``\ ；战役 ``sc_build_tests`` 第 3–4 章。

占领与默认占领命令
------------------

目标侧 — ``capture_hp_threshold`` （写在可被夺取的建筑/单位上）：

| 值 | 含义 |
| --- | --- |
| ``0`` （默认） | 不可通过血量阈值夺取 |
| ``100`` | 接触即占领：单位到位后直接转变阵营，不造成伤害；右键默认命令为占领（见 ``can_capture``\ ） |
| ``30`` 等 | 战斗中血量 ≤ 该百分比时可夺取（走正常伤害与 ``damage_effects`` 逻辑） |

攻击方 — ``can_capture`` （写在士兵/工人等有攻击能力的单位上）：

| 值 | 含义 |
| --- | --- |
| ``1`` （默认） | 右键 ``capture_hp_threshold 100`` 的敌方目标 → 默认 占领 ；AI 对该目标也走接触即占领 |
| ``0`` | 同上目标 → 默认 攻击/移动 ；AI 正常攻击，不自动占领 |

前提：本单位有 ``attack`` 技能，目标为存活、可受伤的敌方单位/建筑。

示例 — 只有步兵能占领兵营，弓箭手只能打::

    def captured_barracks
    class building
    capture_hp_threshold 100
    ...

    def footman
    class soldier
    can_capture 1
    ...

    def archer
    class soldier
    can_capture 0
    ...

随机地图 POI ``captured_barracks`` 与 HoMM 式玩法见 ``player/英雄无敌与文明5玩法说明.htm``\ 。

Ship repair (since 1.4.1.1)
----------------------------

工人或建筑上设置 ``can_repair_ships 1``。工人修理相邻岸边的舰船（6 格）；建筑自动修理邻近水域中的舰船（8 格）。

星际争霸模组新关键字（1.5.2.4 起）
----------------------------------

下面这组关键字让同一份 ``rules.txt`` 同时支持星际 1 与星际 2 风格的模组。
引擎不写死任何单位名，全部由数据驱动。参考实现：``mods/starcraft/rules.txt`` 。

护盾层（神族等离子护盾 / SC2 护盾）
>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>

单位可以在血量之前额外带一层**护盾池**。伤害先扣护盾，溢出部分才打到血量。

| 属性 | 作用 |
| --- | --- |
| ``shield_max \<血量\>`` | 护盾池上限（0 表示没有护盾） |
| ``shield_start \<血量\>`` | 出场时的护盾值（默认等于 ``shield_max`` ） |
| ``shield_regen \<血量\>`` | 每次回复的护盾点数 |
| ``shield_regen_cd \<秒\>`` | 两次回复之间的间隔 |
| ``shield_regen_ready \<秒\>`` | 首次回复的前摇 |
| ``shield_pierce 1`` | 该单位的伤害无视**对方**的护盾层（例如 psi storm） |

受到伤害会重置回复计时，所以单位脱战 ``shield_regen_ready`` + ``shield_regen_cd``
秒之后才开始回盾 —— 这就是星际的等离子护盾行为。

示例（带等离子护盾的神族圣堂武士，配合护盾升级）::

    def zealot
    is_a sc_light
    shield_max 60
    shield_regen 2
    shield_regen_cd 2
    shield_regen_ready 5

升级用现有的 ``effect bonus`` 行加护盾上限::

    def protoss_plasma_shields_2
    is_a upgrade
    effect bonus shield_max 10

加值会同时放大**当前**护盾，升级后不会留下一个偏小的旧护盾池。

折跃传送门 / 虫道（瞬间召唤单位）
>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>

建筑可以把单位瞬间传送到远处的格子 —— 神族**折跃传送门**与异虫**虫道**用的是
同一套引擎原语。

| 属性 | 作用 |
| --- | --- |
| ``warp_in_types \<类型\> [<类型>…]`` | 该建筑可召唤的单位类型（空格分隔） |
| ``warp_in_charge N`` | 充能次数：用尽后需要等待充能 |
| ``warp_in_recharge \<秒\>`` | 充能所需秒数（0 表示无冷却） |
| ``warp_in_needs_field \<名字\>`` | 目标格必须带有的建造场（``psi`` 、``creep`` ）；留空表示不需要 |
| ``warp_in_field_radius_m \<米\>`` | 建筑投射的场半径（米） |
| ``warp_in_effect \<类型\>`` | 在落点部署的特效类型（可选） |
| ``warp_in_skill \<关键字\>`` | 建筑对应的命令关键字（``warp_in`` 或 ``nydus_in`` ） |

只要建筑声明了 ``warp_in_types`` ，它就会自动在自己的命令菜单里获得对应命令
（右键建筑 → 选择单位类型 → 点击目标格）。目标格必须带有所需的建造场，且位于
``warp_in_field_radius_m`` 半径内；每次召唤消耗一次充能并开始充能计时。

示例::

    def warp_gate
    is_a protoss_building
    warp_in_types zealot dragoon stalker
    warp_in_charge 2
    warp_in_recharge 45
    warp_in_needs_field psi
    warp_in_field_radius_m 20
    warp_in_skill warp_in

    def nydus
    is_a zerg_building
    warp_in_types zergling hydralisk
    warp_in_charge 3
    warp_in_recharge 60
    warp_in_needs_field creep
    warp_in_field_radius_m 24
    warp_in_skill nydus_in

建筑燃烧自毁（低血量着火）
>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>

建筑血量降到阈值以下就会着火，持续掉血直到爆炸 —— 这就是星际 1 / 2 的「建筑着火」
机制。

| 属性 | 作用 |
| --- | --- |
| ``burn_hp_threshold_pct \<百分比\>`` | 血量低于最大值的这个百分比时开始燃烧（默认 33） |
| ``burn_damage \<血量\>`` | 每次燃烧扣血，与 ``hp_max`` 同一量级（0 表示不会燃烧） |
| ``burn_interval \<秒\>`` | 两次燃烧扣血的间隔（默认 1） |

示例::

    def sc_building
    is_a building
    burn_hp_threshold_pct 33
    burn_damage 5
    burn_interval 1

脱战回血（异虫自然回复）
>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>

已有的 ``hp_regen`` / ``hp_regen_cd`` / ``hp_regen_ready`` 关键字即可实现脱战回血：
单位每 ``hp_regen_cd`` 秒回复 ``hp_regen`` 点血量，但必须先脱战
``hp_regen_ready`` 秒才开始回复。模组只要把它们写在一个基类上::

    def zerg_unit
    is_a sc_light
    hp_regen 0.5
    hp_regen_cd 5
    hp_regen_ready 8

单位不互相阻挡（星际的「不卡位」）
>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>

``collision 0`` 会把单位移出碰撞矩阵，单位之间可以互相穿过，而不是互相挡住 ——
这就是星际的移动模型：士兵之间不卡位，但建筑仍然挡路。

| 属性 | 作用 |
| --- | --- |
| ``collision 0`` | 该单位不阻挡其它单位，也不会被其它单位挡住 |
| ``collision 1`` | 阻挡其它单位（默认） |

示例::

    def sc_light
    is_a unit
    collision 0

建筑保持 ``collision 1`` 。

水上铺桥（逐格桥段）
--------------------

工人可在纯水路方格上建造 ``is_buildable_on_water_only 1`` 的桥段；完工后应用 ``bridge_terrain``（如 ``bridge_deck``）。脚手架阶段播报与其它 ``buildingsite`` 相同（「木桥桥段 在建筑」），脚步声读 ``bridge_terrain`` 的 ``ground``。详见 `水上铺桥 <water-bridge-building.htm>`_。

Inheritance (since 1.3.8.3)
-----------------------------

::

    is_a footman                    ; 全部属性
    is_a footman(hp_max mdg)        ; 选择性继承
    is_a footman(apart hp_max)      ; 排除继承（apart 写法）
    is_a footman(-hp_max)           ; 排除继承（- 前缀，与 apart 等价）
    is_a footman(-hp_max -mdg)      ; 排除多个属性
    is_a footman(mdg) knight(hp_max) ; 多父级

style
------

样式定义在 "ui/style.txt" 以及 "style.txt" 的本地化版本中。

采集、建造、修理与入库音（自 1.4.8.1 / 1.4.8.2）
>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>

采集/建造/修理循环音写在**工人**上：``noise_when_exploiting_*``、``noise_when_building``，修理可另写 ``noise_when_repairing``。立体声坐标用矿床或建筑。工地有农民施工时不再叠播工地自己的锤子声。

入库一击音：``store_resource1``、``store_resource2``…（与 ``resource1`` 金/木/食物/石料对齐）。**不要**写 ``store_resource_0``。字段可写在农民/渔船 **或** 仓库建筑；两边都写时用工人那条。立体声仍从仓库播出。

::

    def peasant
    store_resource1 1041
    store_resource2 1042
    store_resource3 1043
    store_resource4 1044

Ctrl+F2 俯视图：图标与单位动画（自 1.4.6.1）
>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>

开启画面（Ctrl+F2）时，模组可提供可选贴图与动画。**不影响 TTS / 盲玩**；缺失资源时自动回退。

**地图绘制优先级**（先命中先用）::

    1. ui/anims/<类型名>/     ; 动画包（精灵表，或可选 Spine 骨骼）
    2. ui/map/<类型名>.png    ; 俯视图静态图（与命令卡分离）
    3. 几何色块               ; 圆点 / 方块示意

攻击线、采矿飞屑等示意特效叠在上述图层之上，与有无动画无关。

**命令卡图标** ``ui/icons/``
  文件名 = ``rules.txt`` 中的类型名或命令关键字，如 ``peasant.png``、``townhall.png``、``train.png``。
  **仅用于**右下角命令卡与生产队列；**不参与**俯视图绘制。
  缺图时会生成色块字母。

**地图静态图** ``ui/map/``
  文件名 = ``rules.txt`` 类型名，如 ``peasant.png``、``goldmine.png``。
  **仅用于** Ctrl+F2 俯视图；缺图则用几何色块（不用生成字母）。
  起步包可用 ``python tools/gen_hud_icons.py`` 同时写入 icons 与 map；同名覆盖即可换更好的图。
  后加入的资源层（活动模组）覆盖主包同名 PNG。

**建筑风格套**（自 1.4.8.3）
  多文明共用同一 ``rules.txt`` 类型名时（aoe2 民兵都是 ``militia``），不要按文明各做一套单位图。决定版做法是区域建筑风格套。
  在 ``ui/architecture.txt`` 里用 ``def <套名>`` + ``factions civ1 civ2 …`` 分组；运行时先找 ``ui/map/<套名>/<类型>.png``，没有再找 ``ui/map/<类型>.png``（命令卡 ``ui/icons`` 同样）。
  中立矿床与野兽只放顶层，不进套子目录。
  ``rim`` 等 RGB 只给 ``python tools/gen_aoe2_hud_icons.py`` 生成起步图用；自己放 PNG 不必跑脚本。
  星际争霸这类模组每种族已有独立类型名（``marine`` / ``zergling`` / ``zealot``），一张 PNG 对一个类型即可，不需要 architecture 子目录。

**动画包** ``ui/anims/<类型名>/``
  详细格式见仓库 ``res/ui/anims/README.txt``。模组路径相同，例如 ``mods/mymod/ui/anims/peasant/``。

  精灵表（推荐，无需额外依赖）示例 ``meta.json``::

      {
        "backend": "spritesheet",
        "sheet": "sheet.png",
        "frame_w": 32,
        "frame_h": 32,
        "fps": 8,
        "animations": {
          "idle":   {"row": 0, "frames": 4},
          "walk":   {"row": 1, "frames": 6},
          "attack": {"row": 2, "frames": 4},
          "gather": {"row": 3, "frames": 4}
        }
      }

  也可在 ``animations`` 里列出单帧文件名，或使用 ``idle/0.png``、``idle/1.png`` 这类目录。
  引擎按当前命令在 ``idle`` / ``walk`` / ``attack`` / ``gather`` / ``build`` 间切换。

  Spine 骨骼（可选）::

      {
        "backend": "spine",
        "spine": {
          "skeleton": "skeleton.json",
          "atlas": "skeleton.atlas"
        }
      }

  需要本机有可用的 Spine↔pygame 运行库（如 ``spine_pygame`` / ``spine``）。
  **未安装或加载失败时静默回退**：同目录精灵表 → ``ui/map`` → 色块。
  SoundRTS **不依赖** Spine 即可运行。

实现：``soundrts/clientgame/game_unit_anim.py``、``game_hud.py``（``get_map_sprite``）、``clientgamegridview.py``。

shortcut
>>>>>>>>

如果定义了快捷键，简单命令、建造命令、训练命令以及使用能力的命令都可以用快捷键下达。

要定义快捷键，定义一个 "shortcut" 属性，后接对应的字母。该字母必须是小写。

如果命令是简单命令，则快捷键必须由该命令定义（例如：patrol）。
如果命令是复合命令（训练、建造、使用能力），则快捷键必须由命令的第二部分定义。
例如，为流星术能力定义一个 "m" 快捷键，这样法师就会有施放流星的 "m" 快捷键。

intro (since 1.4.1.5)
>>>>>>>>>>>>>>>>>>>>>>

在 ``title`` 下添加单位描述::

    def footman
    title 87
    intro 1001

文本须存在于 ``tts.txt`` 中。阵营也可写 ``intro``：选阵营时按 **G** 打开简介子菜单逐句听（自 1.4.7.2）。长简介可在 ``tts.txt`` 用**缩进续行**排版，例如::

    8520 独特单位长弓兵。
      独特科技英皇侍卫、战狼号。
      牧羊更快。

续行会拼进同一 TTS 编号，G 菜单按行朗读；没有换行时仍按句号切开。

Combat sound system (since 1.3.8.2; 1.4.4.6 renamed matk/ratk to mdg/rdg)
>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>

取代旧的攻击音效::

    launch_mdg / launch_rdg
    mdg_hit / rdg_hit / mdg_hit_vs / rdg_hit_vs
    mdg_missed / rdg_missed
    mdg_dodge / rdg_dodge
    launch_charge_mdg / launch_charge_rdg
    charge_mdg_hit / charge_rdg_hit
    casting
    disappear
    weapon_switched
    death / falling / falling_delay / falling_on_<terrain>
    move / move_on_<terrain>

**战斗喊杀（自 1.4.5.0 起分层播放；详见 :doc:`battle-shouts`）**

- ``shouts`` — 接战喊杀音池；建议在 ``def walking_unit`` 定义，供步兵/弓手等继承

**脚步声与倒地音效（自 1.3.9.1 起；1.4.5.0 起 ``move_on_`` / ``falling_on_`` 支持地形类型名）**

在 ``def unit``（或具体单位）的 ``style.txt`` 中可写：

- ``move`` — 默认脚步声
- ``move_on_<键>`` — 按地形变化的脚步声
- ``falling`` — 死亡后的倒地音效（通用）
- ``falling_delay <秒>`` — 先播 ``death``，延迟后再播 ``falling``；省略或为 0 则立即播放
- ``falling_on_<键>`` — 按地形变化的倒地音效

``<键>`` 的匹配顺序（``move_on_`` 与 ``falling_on_`` 相同）：

1. **地形类型名** — 单位所在格的 ``rules.txt`` / ``style.txt`` 定义名（如 ``ocean``、``plain``、``mountain``）。若地图启用子格地形，使用单位坐标处的子格类型。
2. **ground 类别** — 该地形在 ``style.txt`` 上的 ``ground`` 值（如 ``creek`` 的 ``ground water`` → 匹配 ``move_on_water`` / ``falling_on_water``）。

地形类型名优先于 ``ground``。例如 ``ocean`` 没有 ``ground`` 时仍可用 ``falling_on_ocean``；``creek`` 上若同时写了 ``falling_on_creek`` 与 ``falling_on_water``，优先播放前者。

示例::

    def unit
    move 1052 1053
    move_on_ocean 1088 1348
    move_on_water 1088 1348
    move_on_grass 1053 1054
    falling 80051
    falling_delay 1
    falling_on_ocean fallwater
    falling_on_water splash

仅 **地面单位** 使用所在格的地形脚步声；无匹配时回退到 ``move``。若格内静止物体（建筑、树木等）更近，也会尝试 ``move_on_<物体类型名>``，再尝试其 ``ground`` 类别。

配置了 ``damage_seq`` 连发的单位，每一发都会触发 ``launch_mdg`` / ``launch_rdg``。可在同一行
写多个音效 ID，使各发从中选取。

``mdg_hit_vs`` / ``rdg_hit_vs`` 可以按目标类型播放不同命中音效。目标匹配范围包括：
单位类型、单位继承类型，以及目标当前身上的 buff/debuff 类型。例如::

    def swordsman
    mdg_hit_vs b_absolute_defense iron_clang

当 ``swordsman`` 打中带有 ``b_absolute_defense`` 的目标时，会播放 ``iron_clang``。

1.4.4.6 起，文档与内置资源统一使用 ``mdg`` / ``rdg`` 命名。旧 ``matk`` / ``ratk``
字段仍作为兼容 fallback，可供旧 mod 继续工作。

技能、buff 和 debuff 还可以定义触发音效::

    def skill_counter
    alert counter_alert
    ready counter_ready
    triggered counter_proc

    def b_absolute_defense
    triggered shield_on
    noise loop shield_hum

技能手动释放时播放 ``alert``；如果技能规则含 ``ready \<秒\>``，可在技能 style 中写
``ready \<sound\>``，手动释放与自动触发技能都会在前摇开始时播放。通过 ``active_trigger_skills``、``passive_trigger_skills``、
``attack_trigger_skills`` 或 ``attack_replace_skills`` 自动触发时，优先播放 ``triggered``，
未配置则回退到 ``alert``。buff/debuff 通过触发字段应用时，如果配置了 ``triggered``，
会额外播放一次。buff/debuff 的持续状态音效必须显式写成 ``noise loop \<sound\>`` 或
``noise repeat \<interval\> \<sound...\>``；只写 ``noise \<sound\>`` 不会自动当作循环音效。

阵型（自 1.5.0.2 起）
>>>>>>>>>>>>>>>>>>>>

默认关闭。模组在 ``def parameters`` 中写 ``formations 1`` 后，多选可移动军事单位会按 ``class formation`` 排布格内落点（帝国 2 决定版：横排、方阵、交错、两翼）。

::

    formations 1
    default_formation formation_line
    formation_keep_pace 1
    formation_units infantry cavalry archer_unit siege_unit monk
    formation_ranks melee ranged siege
    formation_rank_melee infantry cavalry
    formation_rank_ranged archer_unit
    formation_rank_siege siege_unit monk
    formation_front_rank melee
    formation_default_rank melee
    formation_range_rank ranged

    def formation_line
    class formation
    shape line
    spacing 1.5
    rank_gap 1.8
    ranks melee ranged siege
    keep_pace 1

    def formation_circle
    class formation
    shape circle
    spacing 1.5
    mdg 20%
    speed -30%

排面名完全由规则决定：``formation_ranks`` 列出名字（可改名、可增减）；每个名字一张 ``formation_rank_<名>`` 的 ``is_a`` 表。省略 ``formation_ranks`` 时从已有 ``formation_rank_*`` 推断。``formation_default_rank`` 为未匹配时的排；``formation_range_rank`` 为 ``rdg_range`` 大于 ``mdg_range`` 时的排；接敌先锋默认是当前阵型 ``ranks`` 的第一排（也可用 ``formation_front_rank``）。自定义排在 style 里写 ``title``；``melee`` / ``ranged`` / ``siege`` 仍可用内置语音。

``shape``：直角坐标 ``line`` / ``box`` / ``staggered`` / ``flank``，或极坐标 ``ring`` / ``arc``（别名 ``circle`` / ``round`` → 圆环，``wedge`` / ``cone`` → 扇形）。未知 ``shape`` 若写了 ``radius`` / ``arc_span`` / ``rings`` 也走极坐标，不必改引擎。``radius`` 为米（0=按 ``spacing`` 与人数估算）。``arc_span`` 为度（0 时圆环 360、扇形 180）。``arc_start`` 缺省自动。``rings`` / ``ring_gap`` 为同心环；``ring_rank out`` 把 ``ranks`` 里第一个排到外圈。间距单位是米（内部 PRECISION 毫米）。``flank_gap`` 仅两翼阵型使用。``max_front`` 为每排人数上限（0=按格子宽度）。单位可写 ``use_formation 1`` 或 ``formation_rank melee``；未写则用上面的 ``is_a`` 表。命令菜单列出每个 ``class formation`` 的 ``set_formation <类型>``（再选当前阵型会按人所在格子就地重整，全选不会把全图收成一队）。``cycle_formation`` 不进语音菜单，默认热键 ``CTRL SHIFT f``，可在热键编辑器里改。style：``def set_formation`` 以及各阵型 ``title``；``def parameters`` 的 ``formation_change`` 为换阵音效。编队 ``go`` 到格子保持排面；点到敌人则散开集火。空闲 ``offensive`` 接敌仍保持阵型。有槽的敌人挡路时改打前排（``formation_blocker``）。``guard`` 在阵型开启时为站岗：射程内开火、不走近（``agro_on_sight 0`` 除外，对齐决定版野猪）。``chase`` 仍贴脸。``class formation`` 可另写 ``mdg`` / ``rdg`` / ``mdf`` / ``rdf`` 与 ``mdg_vs`` / ``rdg_vs`` / ``mdf_vs`` / ``rdf_vs``，以及 ``speed``（可负）。绝对值如 ``mdg 2``、``speed -1.5``，或百分比如 ``mdg 20%``、``speed -30%``（按该单位自己的对应属性）。走到槽位成型后加算（走位途中没有）（``speed`` 加在齐步 ``keep_pace`` 之后；``break_formation_hold`` 或集火后失效）；默认 0，帝国 2 四种阵型不加。``mdg_vs`` / ``rdg_vs`` / ``mdf_vs`` / ``rdf_vs`` 走到槽位成型后也可匹配对方当前阵型的 ``class formation`` 名（如 ``formation_wedge``）与形状（``cone`` / ``wedge`` / ``arc`` 等），与单位类型克制叠加；多名形状键只取最具体的一条。规则写标识符，不写「锥形阵」这类译文。对方散开、追击或尚未走到槽位（`formation_ranks_formed`）则不计入。齐步 `keep_pace` 在走位时仍生效。

Menu and game music (since 1.4.0.2)
>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>

在 ``def parameters`` 中::

    menu_music <id>
    campaign_music <id>
    game_creation_music <id>
    server_lobby_music <id>
    game_music <id>
    battle_music <id>
    victory_sound <id>
    defeat_sound <id>
    main_menu_select_sound <id>
    main_menu_confirm_sound <id>

阵营音乐（自 1.4.0.3 起）::

    china_music china
    china_battle_music china_battle

地图覆盖：``map_music``、``map_battle_music``、``map_victory_sound``、``map_defeat_sound``。
音乐文件：``ui/music/\<id\>.mp3`` 或 ``mods/\<mod\>/ui/music/\<id\>.mp3``。

1.5.1.3 新增规则字段
======================

以下 4 个字段是 1.5.1.3 新增（``agro_on_sight`` 在 1.5.0.x 已存在，详见上文「狩猎系统」段）。所有字段均为可选，默认 0；写在 ``def <unit>`` 或 ``def <upgrade>`` 内、``is_a`` 之后即可生效。

``can_fire_on_move``（单位属性，``int`` 0/1，默认 0）
    远程单位在 ``MoveAction`` 行进过程中遇到 ``rdg_range`` 内的敌人时**不**停下来瞄准，继续朝目标推进的同时自动朝最近的敌对目标 ``aim()``。由 ``world_movement.py`` 走路冲突分支 + ``worldaction.py`` 的 ``_fire_on_move_if_applicable`` 协同实现。AoE2 Kipchak（库曼）/ Conquistador（西班牙）等「移动中持续射击」兵种使用此字段。例::

        def kipchak
        is_a cavalry_archer
        rdg 4
        rdg_range 6
        can_fire_on_move 1

``allow_extra_town_center``（科技属性，``int`` 0/N，默认 0，写在 ``def <upgrade>``）
    研究完成后把 ``player.town_center_max`` 加上 N（默认 1）。未来城镇中心建造门槛读 ``player.town_center_max``，默认 1（不变）。AoE2 Cuman Mercenaries（库曼佣兵）使用此字段。例::

        def cuman_mercenaries
        is_a unique_tech
        cost 0 600 300 0
        allow_extra_town_center 1

``relic_loss_immunity``（科技属性，``int`` 0/1，默认 0，写在 ``def <upgrade>``）
    研究完成后把 ``player.relic_loss_immunity = 1``，未来 ``world_relic.py`` 寺院被毁逻辑读此标志，命中则保留圣物（默认仍丢失）。AoE2 Huns Atheism（匈奴无神论）使用此字段。例::

        def atheism
        is_a unique_tech
        cost 0 500 0 0
        relic_loss_immunity 1

``trade_reward_bonus_pct``（科技/阶段属性，``float``，百分比，写在 ``def <upgrade>`` 或 ``on_phase`` 链）
    ``attribute_effects.AttributeEffectsMixin`` 在 ``effect bonus`` 链中解析为 ``player.trade_reward_bonus_pct`` 列表（per-player 累加），市场 / 贸易车结算时读取应用。AoE2 Italians Silk Road（意大利丝路）以及类似的贸易加成文明效果使用此字段。例::

        def silk_road
        is_a unique_tech
        cost 0 400 0 0
        trade_reward_bonus_pct 10

        on_phase imperial_age trade_reward_bonus_pct 20

``build_speed_pct``（种族属性，``int``，百分比，写在 ``def <race>`` 内）
    玩家（self）所有建造进度加快 N%。``worldcreature.BuildingSite.time_cost`` 在 ``ai_build_time_percent`` 之上叠加 ``build_speed_pct``，让 ``on_phase`` 修正在不重新加载规则时即可生效。AoE2 Spanish（西班牙）的村民 30% 建造加速使用此字段。例::

        def spanish
        class race
        is_a Civilization
        build_speed_pct 30

``kill_resource_bonus_pct``（种族属性，``int`` N + 可选 ``target`` 类名，写在 ``def <race>`` 内）
    击杀单位时给 attacker 玩家 ``N%`` 资源奖励。``definitions.py`` 把 ``kill_resource_bonus_pct 30 infantry`` 解析为 ``[{"pct": 30, "target": "infantry"}]``；``target`` 可以是单位 ``type_name``（如 ``infantry``、``cavalry``、``cavalry_archer``），不写则对所有击杀生效。``worldcreature.Creature.die`` 读取 attacker 玩家的 ``faction.kill_resource_bonus_pct`` 列表，匹配 ``target``（含 ``expanded_is_a``）后累加 ``pct`` 乘以基础奖励（resource1=gold）。AoE2 Goths（哥特）的 Huskarl +30% 击杀奖励使用此字段。例::

        def goths
        class race
        is_a Civilization
        kill_resource_bonus_pct 30 infantry

1.5.1.3 团队 / 阵营加成（写在 ``def <race>`` 内的 ``team_*`` 系列）
================================================================

以下字段由 ``world_civ_bonuses`` 提供 ``team_*_pct(player)`` 查询函数，按 ``allied_victory`` 取盟友最大值；与 ``on_phase`` 不同，这些字段在引擎内独立注册，不在 ``effect bonus`` 链中处理。

``team_supplies_pct``（int 百分比，写在 ``def <race>`` 内）
    盟友阵营兵营 production_qty +N%。``world_build_rules._set_bonus_production_qty`` 在 ``apply_farm_food_team_pct`` 之后叠加 ``apply_supplies_team_pct``。AoE2 Slavs（斯拉夫）团队供给 +10% 使用此字段。例::

        def slavs
        class race
        is_a Civilization
        team_supplies_pct 10

``team_share_steppe_lancer``（int，写在 ``def <race>`` 内）
    盟友 ``team_share_steppe_lancer`` > 0 时，训练 ``steppe_lancer`` / ``elite_steppe_lancer`` 的 ``population_cost`` 强制为 0（盟友的城堡数代为支付人口槽）。``clientgameorder.ComplexOrder._resolve_costs`` 在 ``ComplexOrder._merge_phase_scalar_cost`` 之后判定。AoE2 Cumans（库曼）团队分享草原突骑使用此字段。例::

        def cumans
        class race
        is_a Civilization
        team_share_steppe_lancer 1

``team_trade_capacity_pct``（int 百分比，写在 ``def <race>`` 内）
    盟友中最大值叠加在 trade cart 单次结算金上。``worldorders.market._credit_reward`` 在 ``trade_reward_bonus_pct`` 之后应用。AoE2 Magyars（马扎尔）团队贸易 +50% 使用此字段。例::

        def magyars
        class race
        is_a Civilization
        team_trade_capacity_pct 50




经典 RTS 模组新增机制参数（魔兽争霸 I/II/III、星际争霸 I/II）
>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>

随游戏发布的整体转换模组（``warcraft1``、``warcraft2``、``warcraft3``、
``starcraft`` + ``starcraft1`` / ``starcraft2``）复用原版引擎，并新增下述旋钮。
引擎不硬编码任何种族或游戏概念，所有行为都写在 ``rules.txt`` 里声明。
地图矿点的数量使用玩家可见的资源单位（``gold_mine 750`` = 750 金），须与
模组的单趟产量 ``extraction_qty`` 成比例——原版地图的 75 尺度是以每趟
1 单位为前提的。

英雄（``warcraft3`` 使用；另见上文的 ``attribute``、``xp_thresholds``、
``revival_time`` 与 ``is_revivable``）::

    def paladin
    attribute strength 22 2.5
    attr_bonus strength hp_max 25 mdg 1
    revival_cost 100 0

``attr_bonus <主属性> <属性> <数值> [<属性> <数值> ...]`` 表示该英雄主属性
每高于基础值一点，就提供各属性 ``数值`` 点加成（每次升级幂等重算）。
``revival_cost`` 按资源槽逐一列出金额（首项对应 ``resource1``），复活时从
玩家库存扣除，付不起时尸体等待。金额为 ``0`` 的槽位免费。

近战触发与伤害附加（默认写在攻击者身上）::

    bash_chance_percent 20
    bash_damage_bonus 80
    bash_stun_ms 1000
    bash_stun_buff wc3_bash_stun
    cleave_percent 35
    cleave_radius 2
    lifesteal_percent 30

``bash_chance_percent``（0-100）每次近战命中时判定；触发时目标额外承受
``bash_damage_bonus`` 点伤害，并获得 ``bash_stun_buff`` 指定的 buff 类
（眩晕时长由该 buff 自身时长决定，``bash_stun_ms`` 仅用于界面展示）。
``cleave_percent`` 使 ``cleave_radius`` 格（以格计）内的附近敌人额外承受
近战伤害的该百分比。``lifesteal_percent`` 按所造成近战伤害的百分比返还
生命给攻击者；也可以写在 buff 上（吸血光环）。

buff 百分比（写在 ``class buff`` 上；需要减益时可写负数）::

    miss_chance_percent 35
    spell_vuln_percent 35
    damage_taken_percent 20
    attack_slow_percent 40
    speed_slow_percent 40

目标身上的 ``miss_chance_percent`` 降低攻击者的命中概率。
``spell_vuln_percent`` 按百分比缩放目标承受的直接法术伤害。
``damage_taken_percent`` 缩放目标承受的全部伤害（正数 = 更易受伤，如腐蚀 /
锁定标记）。``attack_slow_percent`` 拉长攻击间隔（+100 = 间隔翻倍；负数 =
加速）。``speed_slow_percent`` 是对所有生效 buff 求和的有符号移速百分比
——请沿用所扩展模组的符号约定示例。

状态标志（写在 ``class buff`` 上）::

    rooted 1
    stop_actions 1
    invulnerable 1
    block_ranged 1
    block_regen 1

``rooted``：不能移动，仍可攻击。``stop_actions``：buff 持续期间移动、指令与
攻击全部冻结（buff 本身仍会到期）。``invulnerable``：免疫全部伤害。
``block_ranged``：仅免疫远程伤害。``block_regen``：压制护盾/法力回复。

光环（写在单位或建筑上）::

    aura_radius 6
    aura_buffs wc3_devotion_buff wc3_regen_buff
    aura_enemy 0
    aura_include_self 1
    aura_target_types ground_unit

``aura_radius`` 以格计（0 = 无光环）。``aura_buffs`` 列出在半径内对每个单位
刷新的 buff 类（``aura_buff`` 是单 buff 的别名写法）。``aura_enemy 1`` 改为
作用于敌人而非友军；``aura_include_self 1`` 同时作用于光环提供者自身；
``aura_target_types`` 把光环限制在列出的类型名内（留空 = 全部单位）。

真视与亡灵::

    true_sight 1
    is_undead 1

``true_sight`` 如探测器般揭示隐形/潜行敌人。``is_undead`` 标记该单位以便
亡灵针对效果（治疗反伤亡灵、神圣伤害等）对其生效；必须显式声明，不要
靠继承误带。

人口维护税（写在 ``def parameters`` 中，或某个 ``class faction`` 中）::

    upkeep_tiers 50 30 80 60
    upkeep_resources resource1

``upkeep_tiers`` 由重复的 ``<人口百分比> <税率百分比>`` 数对组成：当前人口
百分比达到阈值即适用相应税率（取命中的最高档）。``upkeep_resources`` 列出
被征税的资源槽（缺省 ``resource1``）。仅采集收入被征税；初始资源、贡品与
触发器发放不受影响。

两单位合并（星际执政官式）::

    can_merge_into archon
    merge_time 2

两名友军存活单位若都列出同一目标类型，则在 ``merge_time`` 秒后合并；
新形态生命与护盾为两者之和（封顶）。

运输容器::

    transport_passenger_types ground
    attack_inside_chance 25

``transport_passenger_types`` 限制可登载的单位（``-名称`` 表示排除某类型；
留空 = 不限）。``attack_inside_chance``（0-100，自动钳制）是容器外部命中
改为命中内部乘客的百分比概率。

矿点采集节奏（写在矿床上）::

    gather_max_workers 5
    gather_trip_interval_ms 1000

``gather_max_workers`` 限制 AI 派往该点的工人数量（手动派工仍可超员排队）。
``gather_trip_interval_ms`` 是两名工人进入同一矿点之间的最小间隔毫秒数
（魔兽3金矿用 1000，使单矿出矿节奏不超过每秒一趟）。按矿种的采集时间用
工人身上的动态模式书写，如 ``gather_time_forest 3``（与 ``gather_qty_<类型>``
/ ``gather_rate_<类型>`` 同族）。

脱战回复延迟::

    hp_regen_out_of_combat_delay 6

最后一次战斗后经多少秒才恢复 ``hp_regen``（0 = 立即，沿用旧行为）。

建筑附件（星际式）::

    def techlab
    addon_grants_train_barracks marauder
    addon_grants_train_factory tank thor
    addon_grants_train_starport medivac battlecruiser

附件（停靠在宿主建筑上的建筑）可通过通用写法 ``addon_grants_train``，或按
宿主种类用 ``addon_grants_train_barracks`` / ``addon_grants_train_factory`` /
``addon_grants_train_starport``，为宿主额外授予 ``can_train`` 类型。

默认建筑用地（写在 ``def parameters`` 中）::

    default_building_land build_site

地图条目未生成建筑用地时的兜底用地类型；完整用地类型系统见
``building-land-terrain.rst``。

技能/效果与 buff 半径、到期爆炸、耗蓝治疗::

    debuff_radius 3
    buff_radius 4
    explode_harm 55
    explode_radius 3
    heal_mana_cost 2

``buff_radius`` / ``debuff_radius``（以格计）把技能或效果的 buff/debuff
扩散到目标周围。buff 的 ``explode_harm`` 是到期爆炸时造成的伤害，爆炸半径
为 ``explode_radius`` 格。``heal_mana_cost`` 是每次治疗脉冲消耗的法力
（与 ``mana_max`` 同尺度）；法力不足以支付一次脉冲时治疗直接不生效。

