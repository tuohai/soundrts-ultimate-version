"""
治疗Buff正确使用示例
"""

from soundrts.worldbuff import Buff
from soundrts.lib.nofloat import to_int

# 推荐的治疗增强buff
class HealBuff(Buff):
    """
    治疗增强buff
    
    规则文件中的正确定义：
    def heal
    class buff
    stack 1
    stat heal_level heal_cd heal_radius
    v 1 -7.5 6
    temporary 1
    duration 10
    target_type self
    
    效果：
    - heal_level 增加 1 点（提升治疗效果）
    - heal_cd 减少 7.5 点（减少冷却时间，更快治疗）
    - heal_radius 增加 6 点（扩大治疗范围）
    """
    stack = 1
    stat = ["heal_level", "heal_cd", "heal_radius"]
    v = [to_int("1"), to_int("-7.5"), to_int("6")]
    temporary = 1
    duration = to_int("10")
    target_type = ("self",)

# 如果你想要不同的增幅比例
class HealBuffVariant1(Buff):
    """
    治疗buff变种1：混合百分比和固定值
    
    规则文件定义：
    def heal_variant1
    class buff
    stack 1
    stat heal_level heal_cd heal_radius
    percentage 0 -25 50
    v 1 0 2
    temporary 1
    duration 10
    target_type self
    
    效果：
    - heal_level 增加 1 点固定值
    - heal_cd 减少 25%
    - heal_radius 增加当前值的50% + 2点固定值
    """
    stack = 1
    stat = ["heal_level", "heal_cd", "heal_radius"]
    percentage = [0, -25, 50]
    v = [to_int("1"), to_int("0"), to_int("2")]
    temporary = 1
    duration = to_int("10")
    target_type = ("self",)

# 如果你想要所有属性都有相同的增幅
class HealBuffSimple(Buff):
    """
    简单治疗buff：所有属性相同增幅
    
    规则文件定义：
    def heal_simple
    class buff
    stack 1
    stat heal_level heal_cd heal_radius
    v 2
    temporary 1
    duration 10
    target_type self
    
    效果：所有三个属性都增加2点
    """
    stack = 1
    stat = ["heal_level", "heal_cd", "heal_radius"]
    v = to_int("2")  # 单个值应用到所有属性
    temporary = 1
    duration = to_int("10")
    target_type = ("self",)

if __name__ == "__main__":
    print("治疗Buff示例")
    print("=" * 40)
    
    # 展示不同的治疗buff配置
    buffs = [HealBuff, HealBuffVariant1, HealBuffSimple]
    
    for buff_class in buffs:
        print(f"\n{buff_class.__name__}:")
        print(f"  影响属性: {buff_class.stat}")
        if hasattr(buff_class, 'percentage') and buff_class.percentage:
            print(f"  百分比增幅: {buff_class.percentage}")
        print(f"  固定值增幅: {buff_class.v}")
        print(f"  持续时间: {buff_class.duration / 1000}秒")
        
        # 模拟效果
        print("  效果预览:")
        if isinstance(buff_class.stat, list):
            for i, stat in enumerate(buff_class.stat):
                if isinstance(buff_class.v, list):
                    v_val = buff_class.v[i]
                else:
                    v_val = buff_class.v
                    
                effect = f"{'+' if v_val > 0 else ''}{v_val / 1000}"
                print(f"    {stat}: {effect}")
        else:
            effect = f"{'+' if buff_class.v > 0 else ''}{buff_class.v / 1000}"
            print(f"    {buff_class.stat}: {effect}") 