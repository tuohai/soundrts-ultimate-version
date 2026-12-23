"""
实用治疗Buff配置示例

基于用户需求：治疗量1，治疗冷却1.5秒，治疗半径6
"""

from soundrts.worldbuff import Buff
from soundrts.lib.nofloat import to_int

# 方案1：假设标准初始值的治疗buff
class StandardHealBuff(Buff):
    """
    标准治疗buff - 假设默认值
    
    假设单位默认属性：
    - heal_level = 0 (无治疗能力)
    - heal_cd = 7500 (7.5秒冷却)
    - heal_radius = 0 (无范围治疗)
    
    目标数值：
    - heal_level = 1
    - heal_cd = 1.5秒 (1500毫秒)
    - heal_radius = 6
    
    规则文件定义：
    def heal_standard
    class buff
    stack 1
    stat heal_level heal_cd heal_radius
    v 1 -6000 6
    temporary 1
    duration 10
    target_type self
    """
    stack = 1
    stat = ["heal_level", "heal_cd", "heal_radius"]
    v = [to_int("1"), to_int("-6000"), to_int("6")]  # heal_cd减少6秒(6000毫秒)
    temporary = 1
    duration = to_int("10")
    target_type = ("self",)


# 方案2：使用百分比的治疗buff
class PercentageHealBuff(Buff):
    """
    百分比治疗buff - 更灵活的方案
    
    规则文件定义：
    def heal_percentage
    class buff
    stack 1
    stat heal_level heal_cd heal_radius
    percentage 0 -80 0
    v 1 0 6
    temporary 1
    duration 10
    target_type self
    
    效果：
    - heal_level: +1点固定值
    - heal_cd: 减少80% (7.5秒变成1.5秒)
    - heal_radius: +6点固定值
    """
    stack = 1
    stat = ["heal_level", "heal_cd", "heal_radius"]
    percentage = [0, -80, 0]  # 只对heal_cd使用百分比
    v = [to_int("1"), to_int("0"), to_int("6")]
    temporary = 1
    duration = to_int("10")
    target_type = ("self",)


# 方案3：保守的治疗buff
class ConservativeHealBuff(Buff):
    """
    保守治疗buff - 适中的改善
    
    规则文件定义：
    def heal_conservative
    class buff
    stack 1
    stat heal_level heal_cd heal_radius
    v 1 -3000 6
    temporary 1
    duration 10
    target_type self
    
    效果：
    - heal_level: +1点 (达到目标)
    - heal_cd: 减少3秒 (从7.5秒变成4.5秒，相对保守)
    - heal_radius: +6点 (达到目标)
    """
    stack = 1
    stat = ["heal_level", "heal_cd", "heal_radius"]
    v = [to_int("1"), to_int("-3000"), to_int("6")]
    temporary = 1
    duration = to_int("10")
    target_type = ("self",)


# 方案4：激进的治疗buff
class AggressiveHealBuff(Buff):
    """
    激进治疗buff - 强力提升
    
    规则文件定义：
    def heal_aggressive
    class buff
    stack 1
    stat heal_level heal_cd heal_radius
    percentage 100 -85 100
    v 1 0 6
    temporary 1
    duration 10
    target_type self
    
    效果：
    - heal_level: +100% + 1点固定值
    - heal_cd: 减少85% (接近1.5秒目标)
    - heal_radius: +100% + 6点固定值
    """
    stack = 1
    stat = ["heal_level", "heal_cd", "heal_radius"]
    percentage = [100, -85, 100]
    v = [to_int("1"), to_int("0"), to_int("6")]
    temporary = 1
    duration = to_int("10")
    target_type = ("self",)


# 推荐方案：智能治疗buff
class SmartHealBuff(Buff):
    """
    智能治疗buff - 推荐使用
    
    规则文件定义：
    def heal_smart
    class buff
    stack 1
    stat heal_level heal_cd heal_radius
    percentage 0 -75 0
    v 1 -500 6
    temporary 1
    duration 10
    target_type self
    
    效果：
    - heal_level: +1点固定值 (达到目标1)
    - heal_cd: 减少75% - 0.5秒 (确保接近1.5秒)
    - heal_radius: +6点固定值 (达到目标6)
    
    这个方案结合了百分比和固定值，适应性最好
    """
    stack = 1
    stat = ["heal_level", "heal_cd", "heal_radius"]
    percentage = [0, -75, 0]
    v = [to_int("1"), to_int("-500"), to_int("6")]
    temporary = 1
    duration = to_int("10")
    target_type = ("self",)


if __name__ == "__main__":
    print("实用治疗Buff配置")
    print("=" * 50)
    print("目标: heal_level=1, heal_cd=1.5秒, heal_radius=6")
    print("=" * 50)
    
    buffs = [
        ("标准方案", StandardHealBuff),
        ("百分比方案", PercentageHealBuff), 
        ("保守方案", ConservativeHealBuff),
        ("激进方案", AggressiveHealBuff),
        ("智能方案(推荐)", SmartHealBuff)
    ]
    
    for name, buff_class in buffs:
        print(f"\n{name} - {buff_class.__name__}:")
        print(f"  规则文件:")
        print(f"    stat {' '.join(buff_class.stat)}")
        
        if hasattr(buff_class, 'percentage') and any(p != 0 for p in buff_class.percentage):
            print(f"    percentage {' '.join(map(str, buff_class.percentage))}")
        
        v_display = [str(int(v / 1000)) for v in buff_class.v]
        print(f"    v {' '.join(v_display)}")
        print(f"    temporary {buff_class.temporary}")
        print(f"    duration {int(buff_class.duration / 1000)}")
        
        print(f"  预期效果:")
        effects = []
        for i, stat in enumerate(buff_class.stat):
            effect_parts = []
            
            # 百分比
            if hasattr(buff_class, 'percentage'):
                pct = buff_class.percentage[i]
                if pct != 0:
                    effect_parts.append(f"{pct}%")
            
            # 固定值
            v_val = buff_class.v[i] / 1000
            if v_val != 0:
                effect_parts.append(f"{'+' if v_val > 0 else ''}{v_val}")
            
            effect_desc = " ".join(effect_parts)
            if stat == "heal_cd":
                effect_desc += " (时间以秒为单位)"
            
            print(f"    {stat}: {effect_desc}")
            
    print(f"\n推荐使用: SmartHealBuff (智能方案)")
    print(f"它能最好地适应不同的初始属性值，确保接近目标效果。") 