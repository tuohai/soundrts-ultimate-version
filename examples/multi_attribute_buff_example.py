"""
多属性Buff示例

这个示例展示了如何使用增强的worldbuff.py来创建影响多个属性的buff。

用法示例：
1. 单个buff影响多个属性，每个属性使用相同的值
2. 单个buff影响多个属性，每个属性使用不同的值
3. 向后兼容：单个buff影响单个属性（原有功能）
"""

from soundrts.worldbuff import Buff
from soundrts.lib.nofloat import to_int

# 示例1：治疗增强buff - 同时提升治疗、治疗冷却时间减少、治疗半径
class HealEnhancementBuff(Buff):
    """
    治疗增强buff：
    - 提升heal属性50点
    - 减少heal_cd属性30点（负值表示减少冷却时间）
    - 提升heal_radius属性2点
    
    规则文件中的定义：
    HealEnhancementBuff 1
        stat heal heal_cd heal_radius
        v 50 -30 2
        duration 300
        temporary 1
    """
    duration = to_int("30")  # 30秒持续时间
    temporary = 1           # 临时buff，移除时恢复原值
    stat = ["heal", "heal_cd", "heal_radius"]
    v = [to_int("50"), to_int("-30"), to_int("2")]


# 示例2：战斗狂热buff - 同时影响攻击和防御，但使用相同值
class BattleFrenzyBuff(Buff):
    """
    战斗狂热buff：
    - 同时提升mdg和rdg各20点
    - 但同时降低mdf和rdf各10点
    
    规则文件中的定义：
    BattleFrenzyBuff 1
        stat mdg rdg mdf rdf
        v 20 20 -10 -10
        duration 150
        temporary 1
    """
    duration = to_int("15")  # 15秒持续时间
    temporary = 1
    stat = ["mdg", "rdg", "mdf", "rdf"]
    v = [to_int("20"), to_int("20"), to_int("-10"), to_int("-10")]


# 示例3：简化版 - 单个值应用到所有属性
class AllRoundBuff(Buff):
    """
    全能增强buff：
    - 同时提升多个属性相同的值
    
    如果你只设置了一个v值，它会自动应用到所有stat中的属性
    
    规则文件中的定义：
    AllRoundBuff 1
        stat hp_max mana_max speed
        v 100
        duration 600
        temporary 1
    """
    duration = to_int("60")
    temporary = 1
    stat = ["hp_max", "mana_max", "speed"]
    v = to_int("100")  # 单个值会应用到所有3个属性


# 示例4：百分比和固定值混合
class MixedBuff(Buff):
    """
    混合增强buff：
    - hp增加当前值的50%
    - mana增加固定100点
    
    规则文件中的定义：
    MixedBuff 1
        stat hp mana
        percentage 50 0
        v 0 100
        duration 300
        temporary 1
    """
    duration = to_int("30")
    temporary = 1
    stat = ["hp", "mana"]
    percentage = [50, 0]  # hp增加50%，mana增加0%
    v = [to_int("0"), to_int("100")]  # hp增加0点固定值，mana增加100点固定值


# 示例5：持续伤害/治疗 - dv参数
class RegenerationBuff(Buff):
    """
    再生buff：
    - 每秒恢复hp 10点
    - 每秒恢复mana 5点
    
    规则文件中的定义：
    RegenerationBuff 1
        stat hp mana
        dv 10 5
        dt 1
        duration 600
        temporary 0
    """
    duration = to_int("60")
    temporary = 0
    stat = ["hp", "mana"]
    dv = [to_int("10"), to_int("5")]
    dt = to_int("1")  # 每1秒触发一次


# 示例6：向后兼容 - 原有的单属性buff依然工作
class OldStyleBuff(Buff):
    """
    传统单属性buff - 完全向后兼容
    
    规则文件中的定义：
    OldStyleBuff 1
        stat hp
        v 200
        duration 300
        temporary 1
    """
    duration = to_int("30")
    temporary = 1
    stat = "hp"  # 单个字符串，原有方式
    v = to_int("200")


# 示例7：主动触发的多属性buff
class CombatStanceBuff(Buff):
    """
    战斗姿态buff - 攻击时触发
    - 提升攻击力和攻击速度
    
    规则文件中的定义：
    CombatStanceBuff 1
        stat mdg rdg mdg_cd rdg_cd
        v 30 25 -20 -15
        duration 100
        temporary 1
        is_active 1
        mdg_trigger_rate 80
        rdg_trigger_rate 70
    """
    duration = to_int("10")
    temporary = 1
    stat = ["mdg", "rdg", "mdg_cd", "rdg_cd"]
    v = [to_int("30"), to_int("25"), to_int("-20"), to_int("-15")]
    is_active = True
    mdg_trigger_rate = 80  # 近战攻击80%触发率
    rdg_trigger_rate = 70  # 远程攻击70%触发率


if __name__ == "__main__":
    print("多属性Buff系统示例")
    print("=" * 50)
    
    # 展示各种buff的配置
    buffs = [
        HealEnhancementBuff,
        BattleFrenzyBuff,
        AllRoundBuff,
        MixedBuff,
        RegenerationBuff,
        OldStyleBuff,
        CombatStanceBuff
    ]
    
    for buff_class in buffs:
        print(f"\n{buff_class.__name__}:")
        print(f"  描述: {buff_class.__doc__.split('规则文件')[0].strip()}")
        print(f"  影响属性: {buff_class.stat}")
        if hasattr(buff_class, 'v'):
            print(f"  固定值: {buff_class.v}")
        if hasattr(buff_class, 'percentage') and buff_class.percentage:
            print(f"  百分比: {buff_class.percentage}")
        if hasattr(buff_class, 'dv') and buff_class.dv:
            print(f"  持续变化: {buff_class.dv}")
        print(f"  持续时间: {buff_class.duration / 1000}秒") 