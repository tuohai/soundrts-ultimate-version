"""
percentage列表功能示例

展示如何为不同属性设置不同的百分比增幅
"""

from soundrts.worldbuff import Buff
from soundrts.lib.nofloat import to_int

# 示例1：战士训练buff - 不同属性不同百分比增幅
class WarriorTrainingBuff(Buff):
    """
    战士训练buff：
    - hp_max 增加 30%（生存能力大幅提升）
    - mdg 增加 15%（攻击力适中提升）
    - mdf 增加 20%（防御力较大提升）
    - speed 增加 5%（速度微幅提升）
    
    规则文件中的定义：
    WarriorTrainingBuff 1
        stat hp_max mdg mdf speed
        percentage 30 15 20 5
        duration 600
        temporary 1
    """
    duration = to_int("60")
    temporary = 1
    stat = ["hp_max", "mdg", "mdf", "speed"]
    percentage = [30, 15, 20, 5]


# 示例2：法师专精buff - 混合百分比和固定值
class MageSpecializationBuff(Buff):
    """
    法师专精buff：
    - mana_max 增加当前值的40%（法力值大幅增长）
    - mana_regen 增加固定值20点/秒（固定法力回复）
    - rdg 增加当前值的25%（远程攻击适中增长）
    - rdg_range 增加固定值3点（射程固定增加）
    
    规则文件中的定义：
    MageSpecializationBuff 1
        stat mana_max mana_regen rdg rdg_range
        percentage 40 0 25 0
        v 0 20 0 3
        duration 900
        temporary 1
    """
    duration = to_int("90")
    temporary = 1
    stat = ["mana_max", "mana_regen", "rdg", "rdg_range"]
    percentage = [40, 0, 25, 0]
    v = [to_int("0"), to_int("20"), to_int("0"), to_int("3")]


# 示例3：平衡型buff - 所有属性相同百分比（简化写法）
class BalancedBuff(Buff):
    """
    平衡型buff：
    - 所有属性都增加15%
    
    两种等价的写法：
    
    方法1（显式列表）：
    BalancedBuff 1
        stat hp_max mana_max mdg rdg
        percentage 15 15 15 15
        
    方法2（单个值自动应用）：
    BalancedBuff 1
        stat hp_max mana_max mdg rdg
        percentage 15
    """
    duration = to_int("45")
    temporary = 1
    stat = ["hp_max", "mana_max", "mdg", "rdg"]
    percentage = 15  # 单个值会自动应用到所有属性


# 示例4：不均匀增幅 - 值数量少于属性数量
class UnevenBuff(Buff):
    """
    不均匀增幅buff：
    - hp_max 增加30%
    - mana_max 增加20%
    - 其他属性增加20%（使用最后一个值）
    
    规则文件中的定义：
    UnevenBuff 1
        stat hp_max mana_max mdg rdg mdf rdf
        percentage 30 20
        duration 300
        temporary 1
    
    实际效果：
    - hp_max: +30%
    - mana_max: +20%
    - mdg: +20% (复用最后值)
    - rdg: +20% (复用最后值)
    - mdf: +20% (复用最后值)
    - rdf: +20% (复用最后值)
    """
    duration = to_int("30")
    temporary = 1
    stat = ["hp_max", "mana_max", "mdg", "rdg", "mdf", "rdf"]
    percentage = [30, 20]  # 只设置前两个，其他会自动使用最后的值


# 示例5：复杂的战斗状态buff
class BattleStanceBuff(Buff):
    """
    战斗状态buff：
    结合百分比增幅、固定值增幅和持续效果
    
    规则文件中的定义：
    BattleStanceBuff 1
        stat hp mdg mdf hp_regen
        percentage 0 20 15 0
        v 100 0 0 0
        dv 0 0 0 5
        dt 1
        duration 1200
        temporary 1
    
    效果说明：
    - hp: 固定增加100点（百分比0%）
    - mdg: 增加当前值20%
    - mdf: 增加当前值15%
    - hp_regen: 每秒增加5点回复（dv效果）
    """
    duration = to_int("120")
    temporary = 1
    stat = ["hp", "mdg", "mdf", "hp_regen"]
    percentage = [0, 20, 15, 0]
    v = [to_int("100"), to_int("0"), to_int("0"), to_int("0")]
    dv = [to_int("0"), to_int("0"), to_int("0"), to_int("5")]
    dt = to_int("1")


if __name__ == "__main__":
    print("percentage列表功能示例")
    print("=" * 50)
    
    # 展示各种buff的配置
    buffs = [
        WarriorTrainingBuff,
        MageSpecializationBuff,
        BalancedBuff,
        UnevenBuff,
        BattleStanceBuff
    ]
    
    for buff_class in buffs:
        print(f"\n{buff_class.__name__}:")
        print(f"  影响属性: {buff_class.stat}")
        print(f"  百分比增幅: {buff_class.percentage}")
        if hasattr(buff_class, 'v') and any(val != 0 for val in (buff_class.v if isinstance(buff_class.v, list) else [buff_class.v])):
            print(f"  固定值增幅: {buff_class.v}")
        if hasattr(buff_class, 'dv') and any(val != 0 for val in (buff_class.dv if isinstance(buff_class.dv, list) else [buff_class.dv])):
            print(f"  持续变化: {buff_class.dv}")
        print(f"  持续时间: {buff_class.duration / 1000}秒")
        
        # 展示标准化后的效果
        if isinstance(buff_class.stat, list):
            stat_count = len(buff_class.stat)
            if isinstance(buff_class.percentage, list):
                normalized_percentage = buff_class.percentage[:]
                if len(normalized_percentage) < stat_count:
                    last_val = normalized_percentage[-1] if normalized_percentage else 0
                    normalized_percentage.extend([last_val] * (stat_count - len(normalized_percentage)))
            else:
                normalized_percentage = [buff_class.percentage] * stat_count
            
            print("  实际效果预览:")
            for i, stat in enumerate(buff_class.stat):
                effect_parts = []
                if normalized_percentage[i] != 0:
                    effect_parts.append(f"{normalized_percentage[i]}%")
                if hasattr(buff_class, 'v'):
                    v_val = buff_class.v[i] if isinstance(buff_class.v, list) else buff_class.v
                    if v_val != 0:
                        effect_parts.append(f"{'+' if v_val > 0 else ''}{v_val}")
                effect_desc = " + ".join(effect_parts) if effect_parts else "无变化"
                print(f"    {stat}: {effect_desc}") 