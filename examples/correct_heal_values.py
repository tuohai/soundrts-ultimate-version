"""
修正精度问题的治疗Buff示例

解决用户遇到的数值精度问题：
- 想要治疗量1，但得到了1000的问题
"""

from soundrts.worldbuff import Buff
from soundrts.lib.nofloat import to_int

# 正确的治疗buff - 解决精度问题
class CorrectHealBuff(Buff):
    """
    正确的治疗buff - 精度修正版
    
    目标：
    - heal_level = 1 (真实的治疗量1)
    - heal_cd = 1.5秒
    - heal_radius = 6
    
    规则文件定义：
    def heal_correct
    class buff
    stack 1
    stat heal_level heal_cd heal_radius
    v 0.001 -6000 6
    temporary 1
    duration 10
    target_type self
    
    重要：heal_level 使用 0.001 而不是 1！
    因为游戏内部使用1000倍精度系统
    """
    stack = 1
    stat = ["heal_level", "heal_cd", "heal_radius"]
    v = [to_int("0.001"), to_int("-6000"), to_int("6")]  # 注意0.001而不是1
    temporary = 1
    duration = to_int("10")
    target_type = ("self",)


# 如果你想要治疗量2
class HealLevel2Buff(Buff):
    """
    治疗量2的buff
    
    规则文件定义：
    def heal_level2
    class buff
    stack 1
    stat heal_level heal_cd heal_radius
    v 0.002 -6000 6
    temporary 1
    duration 10
    target_type self
    """
    stack = 1
    stat = ["heal_level", "heal_cd", "heal_radius"]
    v = [to_int("0.002"), to_int("-6000"), to_int("6")]  # 0.002 = 治疗量2
    temporary = 1
    duration = to_int("10")
    target_type = ("self",)


# 如果你想要治疗量3
class HealLevel3Buff(Buff):
    """
    治疗量3的buff
    
    规则文件定义：
    def heal_level3
    class buff
    stack 1
    stat heal_level heal_cd heal_radius
    v 0.003 -6000 6
    temporary 1
    duration 10
    target_type self
    """
    stack = 1
    stat = ["heal_level", "heal_cd", "heal_radius"]
    v = [to_int("0.003"), to_int("-6000"), to_int("6")]  # 0.003 = 治疗量3
    temporary = 1
    duration = to_int("10")
    target_type = ("self",)


# 使用百分比的正确方法
class PercentageCorrectBuff(Buff):
    """
    使用百分比的正确治疗buff
    
    规则文件定义：
    def heal_percentage_correct
    class buff
    stack 1
    stat heal_level heal_cd heal_radius
    percentage 0 -80 0
    v 0.001 0 6
    temporary 1
    duration 10
    target_type self
    
    这样heal_level就是真正的+1，而不是+1000
    """
    stack = 1
    stat = ["heal_level", "heal_cd", "heal_radius"]
    percentage = [0, -80, 0]
    v = [to_int("0.001"), to_int("0"), to_int("6")]  # 0.001 = 治疗量1
    temporary = 1
    duration = to_int("10")
    target_type = ("self",)


# 精度对照表
def print_precision_table():
    """显示精度转换对照表"""
    print("SoundRTS精度转换对照表")
    print("=" * 40)
    print("想要的heal_level | 应设置的v值")
    print("-" * 40)
    for i in range(1, 11):
        correct_value = i / 1000
        print(f"       {i}        |    {correct_value}")
    print("=" * 40)
    print("记住：heal_level需要除以1000！")
    print("其他属性(如half_radius)通常不需要除法")


if __name__ == "__main__":
    print("修正精度问题的治疗Buff")
    print("=" * 50)
    
    # 显示精度转换表
    print_precision_table()
    print()
    
    # 展示正确的配置
    buffs = [
        ("治疗量1", CorrectHealBuff),
        ("治疗量2", HealLevel2Buff),
        ("治疗量3", HealLevel3Buff),
        ("百分比方式", PercentageCorrectBuff)
    ]
    
    for name, buff_class in buffs:
        print(f"\n{name} - {buff_class.__name__}:")
        print(f"  规则文件中应该写:")
        print(f"    stat {' '.join(buff_class.stat)}")
        
        if hasattr(buff_class, 'percentage') and any(p != 0 for p in buff_class.percentage):
            print(f"    percentage {' '.join(map(str, buff_class.percentage))}")
        
        # 显示原始值（用户应该在规则文件中写的值）
        v_display = []
        for i, v in enumerate(buff_class.v):
            if buff_class.stat[i] == "heal_level":
                # heal_level显示真实的小数值
                v_display.append(str(v / 1000000))  # to_int puts it in microseconds
            else:
                # 其他属性显示整数值
                v_display.append(str(int(v / 1000)))
        
        print(f"    v {' '.join(v_display)}")
        print(f"    temporary {buff_class.temporary}")
        print(f"    duration {int(buff_class.duration / 1000)}")
        
        print(f"  实际游戏中的效果:")
        for i, stat in enumerate(buff_class.stat):
            if stat == "heal_level":
                actual_value = buff_class.v[i] / 1000  # 实际的治疗量
                print(f"    {stat}: {actual_value}")
            elif stat == "heal_cd":
                cd_change = buff_class.v[i] / 1000  # 冷却时间变化(秒)
                print(f"    {stat}: {'+' if cd_change > 0 else ''}{cd_change}秒")
            else:
                value = buff_class.v[i] / 1000
                print(f"    {stat}: {'+' if value > 0 else ''}{value}")
    
    print(f"\n🎯 你的正确配置应该是:")
    print(f"def heal")
    print(f"class buff")
    print(f"stack 1")
    print(f"stat heal_level heal_cd heal_radius")
    print(f"v 0.001 7500 6")  # 注意这里！
    print(f"temporary 1")
    print(f"duration 10")
    print(f"target_type self") 