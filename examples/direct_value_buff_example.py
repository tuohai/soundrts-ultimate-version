"""
直接数值Buff示例

现在支持1=1的直观设置！
不再需要复杂的精度转换！
"""

from soundrts.worldbuff import Buff
from soundrts.lib.nofloat import to_int

# 现在你可以直接使用1=1的设置！
class SimpleHealBuff(Buff):
    """
    简单治疗buff - 现在支持直观数值！
    
    用户想要：
    - heal_level = 1
    - heal_cd = 1.5秒  
    - heal_radius = 6
    
    规则文件定义：
    def heal_simple
    class buff
    stack 1
    stat heal_level heal_cd heal_radius
    v 1 1500 6
    temporary 1
    duration 10
    target_type self
    
    ✅ 现在设置v 1就是真正的治疗量1！
    ✅ 不再是1000！
    """
    stack = 1
    stat = ["heal_level", "heal_cd", "heal_radius"]
    v = [to_int("1"), to_int("1500"), to_int("6")]  # 现在1就是1！
    temporary = 1
    duration = to_int("10")
    target_type = ("self",)


# 伤害buff也支持直观数值
class SimpleHarmBuff(Buff):
    """
    简单伤害buff - 直观数值设置
    
    规则文件定义：
    def harm_simple
    class buff
    stack 1
    stat harm_level harm_cd harm_radius
    v 2 -1000 4
    temporary 1
    duration 15
    target_type self
    
    ✅ harm_level设置2就是真正的伤害量2！
    """
    stack = 1
    stat = ["harm_level", "harm_cd", "harm_radius"]
    v = [to_int("2"), to_int("-1000"), to_int("4")]  # harm_level直接设置2
    temporary = 1
    duration = to_int("15")
    target_type = ("self",)


# 混合不同类型的属性
class MixedDirectBuff(Buff):
    """
    混合类型buff - 直接数值属性和普通属性混合
    
    规则文件定义：
    def mixed_direct
    class buff
    stack 1
    stat heal_level hp_max speed harm_level
    v 3 200 50 5
    temporary 1
    duration 20
    target_type self
    
    效果：
    - heal_level: 真正的3点治疗（直接数值）
    - hp_max: +200点生命上限（普通精度）
    - speed: +50点速度（普通精度）
    - harm_level: 真正的5点伤害（直接数值）
    """
    stack = 1
    stat = ["heal_level", "hp_max", "speed", "harm_level"]
    v = [to_int("3"), to_int("200"), to_int("50"), to_int("5")]
    temporary = 1
    duration = to_int("20")
    target_type = ("self",)


# 百分比也支持直观设置
class PercentageDirectBuff(Buff):
    """
    百分比直接数值buff
    
    规则文件定义：
    def percentage_direct
    class buff
    stack 1
    stat heal_level heal_cd harm_level
    percentage 0 -50 100
    v 2 0 1
    temporary 1
    duration 12
    target_type self
    
    效果：
    - heal_level: +2点固定值（真实的2点）
    - heal_cd: 减少50%
    - harm_level: +100% + 1点固定值（真实的1点）
    """
    stack = 1
    stat = ["heal_level", "heal_cd", "harm_level"]
    percentage = [0, -50, 100]
    v = [to_int("2"), to_int("0"), to_int("1")]
    temporary = 1
    duration = to_int("12")
    target_type = ("self",)


# 支持列表的直接数值
class ListDirectBuff(Buff):
    """
    列表形式的直接数值buff
    
    规则文件定义：
    def list_direct
    class buff
    stack 1
    stat heal_level harm_level heal_radius harm_radius
    v 1 3 6 4
    temporary 1
    duration 18
    target_type self
    
    效果：
    - heal_level: 真正的1点治疗
    - harm_level: 真正的3点伤害
    - heal_radius: +6点治疗范围
    - harm_radius: +4点伤害范围
    """
    stack = 1
    stat = ["heal_level", "harm_level", "heal_radius", "harm_radius"]
    v = [to_int("1"), to_int("3"), to_int("6"), to_int("4")]
    temporary = 1
    duration = to_int("18")
    target_type = ("self",)


if __name__ == "__main__":
    print("直接数值Buff示例 - 1=1的直观设置！")
    print("=" * 60)
    print("✅ 现在heal_level和harm_level支持直观数值设置！")
    print("✅ 设置v为1就是真正的1，不是1000！")
    print("=" * 60)
    
    buffs = [
        ("简单治疗", SimpleHealBuff),
        ("简单伤害", SimpleHarmBuff),
        ("混合类型", MixedDirectBuff),
        ("百分比混合", PercentageDirectBuff),
        ("列表设置", ListDirectBuff)
    ]
    
    for name, buff_class in buffs:
        print(f"\n{name} - {buff_class.__name__}:")
        print(f"  规则文件写法:")
        print(f"    stat {' '.join(buff_class.stat)}")
        
        if hasattr(buff_class, 'percentage') and any(p != 0 for p in buff_class.percentage):
            print(f"    percentage {' '.join(map(str, buff_class.percentage))}")
        
        # 显示用户应该在规则文件中写的v值
        v_display = []
        for i, v in enumerate(buff_class.v):
            stat = buff_class.stat[i]
            if stat in ["heal_level", "harm_level"]:
                # 直接数值属性，显示原始输入值
                v_display.append(str(int(v / 1000)))
            else:
                # 其他属性，显示原始输入值
                v_display.append(str(int(v / 1000)))
        
        print(f"    v {' '.join(v_display)}")
        print(f"    temporary {buff_class.temporary}")
        print(f"    duration {int(buff_class.duration / 1000)}")
        
        print(f"  游戏中的实际效果:")
        for i, stat in enumerate(buff_class.stat):
            v_val = buff_class.v[i] / 1000
            
            if stat in ["heal_level", "harm_level"]:
                # 直接数值属性，显示真实的游戏数值
                print(f"    {stat}: 真正的{int(v_val)}点")
            elif stat.endswith("_cd"):
                # 冷却时间以秒为单位
                print(f"    {stat}: {'+' if v_val > 0 else ''}{v_val}秒")
            else:
                # 其他属性
                print(f"    {stat}: {'+' if v_val > 0 else ''}{v_val}")
    
    print(f"\n🎯 现在你可以这样设置你的治疗buff：")
    print(f"def heal")
    print(f"class buff")
    print(f"stack 1")
    print(f"stat heal_level heal_cd heal_radius")
    print(f"v 1 1500 6  ← 现在1就是真正的治疗量1！")
    print(f"temporary 1")
    print(f"duration 10")
    print(f"target_type self")
    
    print(f"\n✨ 支持直观数值的属性:")
    print(f"  - heal_level: 治疗量（1=1点治疗）")
    print(f"  - harm_level: 伤害量（1=1点伤害）")
    print(f"\n📝 其他属性保持原有的精度系统:")
    print(f"  - heal_cd, harm_cd: 以毫秒为单位")
    print(f"  - heal_radius, harm_radius: 范围数值")
    print(f"  - 其他所有属性: 使用原有精度系统") 