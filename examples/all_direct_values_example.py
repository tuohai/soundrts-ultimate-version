"""
全属性直观数值示例

现在大部分属性都支持1=1的直观设置！
告别复杂的精度转换！
"""

from soundrts.worldbuff import Buff
from soundrts.lib.nofloat import to_int

# 基础属性直观设置
class BasicAttributesBuff(Buff):
    """
    基础属性buff - 直观数值设置
    
    规则文件定义：
    def basic_attributes
    class buff
    stack 1
    stat hp hp_max mana mana_max speed
    v 100 500 50 200 10
    temporary 1
    duration 30
    target_type self
    
    ✅ 现在所有这些都是直观数值：
    - hp: 真正的100点生命值
    - hp_max: 真正的500点最大生命值
    - mana: 真正的50点魔法值
    - mana_max: 真正的200点最大魔法值
    - speed: 真正的10点速度
    """
    stack = 1
    stat = ["hp", "hp_max", "mana", "mana_max", "speed"]
    v = [to_int("100"), to_int("500"), to_int("50"), to_int("200"), to_int("10")]
    temporary = 1
    duration = to_int("30")
    target_type = ("self",)


# 攻击防御属性直观设置
class CombatAttributesBuff(Buff):
    """
    攻击防御属性buff - 直观数值设置
    
    规则文件定义：
    def combat_attributes
    class buff
    stack 1
    stat mdg rdg mdf rdf
    v 25 30 15 20
    temporary 1
    duration 20
    target_type self
    
    ✅ 攻击防御属性直观设置：
    - mdg: 真正的25点近战攻击力
    - rdg: 真正的30点远程攻击力
    - mdf: 真正的15点近战防御力
    - rdf: 真正的20点远程防御力
    """
    stack = 1
    stat = ["mdg", "rdg", "mdf", "rdf"]
    v = [to_int("25"), to_int("30"), to_int("15"), to_int("20")]
    temporary = 1
    duration = to_int("20")
    target_type = ("self",)


# 范围属性直观设置
class RangeAttributesBuff(Buff):
    """
    范围属性buff - 直观数值设置
    
    规则文件定义：
    def range_attributes
    class buff
    stack 1
    stat mdg_range rdg_range heal_range harm_range
    v 2 5 4 3
    temporary 1
    duration 25
    target_type self
    
    ✅ 范围属性直观设置：
    - mdg_range: 真正的2点近战射程
    - rdg_range: 真正的5点远程射程
    - heal_range: 真正的4点治疗射程
    - harm_range: 真正的3点伤害射程
    """
    stack = 1
    stat = ["mdg_range", "rdg_range", "heal_range", "harm_range"]
    v = [to_int("2"), to_int("5"), to_int("4"), to_int("3")]
    temporary = 1
    duration = to_int("25")
    target_type = ("self",)


# 半径属性直观设置
class RadiusAttributesBuff(Buff):
    """
    半径属性buff - 直观数值设置
    
    规则文件定义：
    def radius_attributes
    class buff
    stack 1
    stat heal_radius harm_radius mdg_radius rdg_radius
    v 6 4 3 5
    temporary 1
    duration 15
    target_type self
    
    ✅ 半径属性直观设置：
    - heal_radius: 真正的6点治疗半径
    - harm_radius: 真正的4点伤害半径
    - mdg_radius: 真正的3点近战半径
    - rdg_radius: 真正的5点远程半径
    """
    stack = 1
    stat = ["heal_radius", "harm_radius", "mdg_radius", "rdg_radius"]
    v = [to_int("6"), to_int("4"), to_int("3"), to_int("5")]
    temporary = 1
    duration = to_int("15")
    target_type = ("self",)


# 治疗伤害等级直观设置
class LevelAttributesBuff(Buff):
    """
    等级属性buff - 直观数值设置
    
    规则文件定义：
    def level_attributes
    class buff
    stack 1
    stat heal_level harm_level
    v 2 3
    temporary 1
    duration 10
    target_type self
    
    ✅ 等级属性直观设置：
    - heal_level: 真正的2点治疗等级
    - harm_level: 真正的3点伤害等级
    """
    stack = 1
    stat = ["heal_level", "harm_level"]
    v = [to_int("2"), to_int("3")]
    temporary = 1
    duration = to_int("10")
    target_type = ("self",)


# 溅射属性直观设置
class SplashAttributesBuff(Buff):
    """
    溅射属性buff - 直观数值设置
    
    规则文件定义：
    def splash_attributes
    class buff
    stack 1
    stat mdg_splash rdg_splash mdg_splash_decay_min rdg_splash_decay_min
    v 50 60 10 15
    temporary 1
    duration 18
    target_type self
    
    ✅ 溅射属性直观设置：
    - mdg_splash: 真正的50点近战溅射
    - rdg_splash: 真正的60点远程溅射
    - mdg_splash_decay_min: 真正的10点近战溅射最小衰减
    - rdg_splash_decay_min: 真正的15点远程溅射最小衰减
    """
    stack = 1
    stat = ["mdg_splash", "rdg_splash", "mdg_splash_decay_min", "rdg_splash_decay_min"]
    v = [to_int("50"), to_int("60"), to_int("10"), to_int("15")]
    temporary = 1
    duration = to_int("18")
    target_type = ("self",)


# 混合直观和精度属性
class MixedPrecisionBuff(Buff):
    """
    混合精度buff - 同时包含直观数值和精度属性
    
    规则文件定义：
    def mixed_precision
    class buff
    stack 1
    stat heal_level heal_cd heal_radius hp_regen
    v 1 1500 6 5
    temporary 1
    duration 12
    target_type self
    
    效果：
    - heal_level: 真正的1点治疗（直观数值）
    - heal_cd: 1.5秒冷却时间（精度系统，毫秒）
    - heal_radius: 真正的6点半径（直观数值）
    - hp_regen: 每秒5点生命回复（精度系统）
    """
    stack = 1
    stat = ["heal_level", "heal_cd", "heal_radius", "hp_regen"]
    v = [to_int("1"), to_int("1500"), to_int("6"), to_int("5")]
    temporary = 1
    duration = to_int("12")
    target_type = ("self",)


# 全能超级buff
class UltimateBuff(Buff):
    """
    全能超级buff - 展示大部分直观数值属性
    
    规则文件定义：
    def ultimate
    class buff
    stack 1
    stat hp hp_max mana mana_max mdg rdg mdf rdf speed heal_level harm_level
    v 200 1000 100 500 30 35 20 25 15 3 4
    temporary 1
    duration 60
    target_type self
    
    ✅ 全部使用直观数值，设置什么就是什么！
    """
    stack = 1
    stat = ["hp", "hp_max", "mana", "mana_max", "mdg", "rdg", "mdf", "rdf", "speed", "heal_level", "harm_level"]
    v = [to_int("200"), to_int("1000"), to_int("100"), to_int("500"), to_int("30"), to_int("35"), to_int("20"), to_int("25"), to_int("15"), to_int("3"), to_int("4")]
    temporary = 1
    duration = to_int("60")
    target_type = ("self",)


if __name__ == "__main__":
    print("全属性直观数值设置示例")
    print("=" * 60)
    print("✅ 现在大部分属性都支持1=1的直观设置！")
    print("✅ 设置多少就是多少，不再有复杂的精度转换！")
    print("=" * 60)
    
    buffs = [
        ("基础属性", BasicAttributesBuff),
        ("攻击防御", CombatAttributesBuff),
        ("射程属性", RangeAttributesBuff),
        ("半径属性", RadiusAttributesBuff),
        ("等级属性", LevelAttributesBuff),
        ("溅射属性", SplashAttributesBuff),
        ("混合精度", MixedPrecisionBuff),
        ("全能超级", UltimateBuff)
    ]
    
    # 显示支持直观数值的属性列表
    from soundrts.worldbuff import DIRECT_VALUE_STATS, PRECISION_STATS
    
    print("\n📋 属性分类：")
    print(f"\n✅ 支持直观数值的属性（{len(DIRECT_VALUE_STATS)}个）：")
    for i, stat in enumerate(sorted(DIRECT_VALUE_STATS), 1):
        print(f"  {i:2d}. {stat}")
    
    print(f"\n⚙️ 保持精度系统的属性（{len(PRECISION_STATS)}个）：")
    for i, stat in enumerate(sorted(PRECISION_STATS), 1):
        print(f"  {i:2d}. {stat}")
    
    print("\n" + "=" * 60)
    
    for name, buff_class in buffs:
        print(f"\n{name} - {buff_class.__name__}:")
        print(f"  规则文件写法:")
        print(f"    stat {' '.join(buff_class.stat)}")
        
        # 显示用户应该在规则文件中写的v值
        v_display = []
        for v in buff_class.v:
            v_display.append(str(int(v / 1000)))
        
        print(f"    v {' '.join(v_display)}")
        print(f"    temporary {buff_class.temporary}")
        print(f"    duration {int(buff_class.duration / 1000)}")
        
        print(f"  游戏中的实际效果:")
        for i, stat in enumerate(buff_class.stat):
            v_val = int(buff_class.v[i] / 1000)
            
            if stat in DIRECT_VALUE_STATS:
                print(f"    {stat}: 真正的{v_val}点 ✅")
            elif stat in PRECISION_STATS:
                if stat.endswith("_cd") or stat.endswith("_ready"):
                    print(f"    {stat}: {v_val}毫秒 ({v_val/1000}秒) ⚙️")
                else:
                    print(f"    {stat}: {v_val}点(精度系统) ⚙️")
            else:
                print(f"    {stat}: {v_val}点 (默认精度)")
    
    print(f"\n🎯 现在你可以直观地设置大部分属性：")
    print(f"def super_buff")
    print(f"class buff")
    print(f"stat hp mdg speed heal_level")
    print(f"v 100 20 5 2    ← 直接设置：100血, 20攻击, 5速度, 2治疗")
    print(f"temporary 1")
    print(f"duration 30")
    print(f"target_type self")
    
    print(f"\n💡 规则：")
    print(f"  ✅ 直观数值：设置什么就是什么")
    print(f"  ⚙️ 精度系统：主要是时间类属性，需要考虑单位")
    print(f"  🔄 向后兼容：所有原有buff定义依然有效") 