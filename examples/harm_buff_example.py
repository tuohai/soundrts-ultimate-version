"""
伤害Buff示例

展示如何使用harm相关属性创建各种伤害buff
"""

from soundrts.worldbuff import Buff
from soundrts.lib.nofloat import to_int

# 示例1：基础伤害增强buff
class HarmEnhancementBuff(Buff):
    """
    伤害增强buff
    
    规则文件中的定义：
    def harm_enhancement
    class buff
    stack 1
    stat harm_level harm_cd harm_radius
    v 2 -1000 3
    temporary 1
    duration 15
    target_type self
    
    效果：
    - harm_level 增加 2 点（提升伤害效果）
    - harm_cd 减少 1000 点（减少冷却时间1秒）
    - harm_radius 增加 3 点（扩大伤害范围）
    """
    stack = 1
    stat = ["harm_level", "harm_cd", "harm_radius"]
    v = [to_int("2"), to_int("-1000"), to_int("3")]
    temporary = 1
    duration = to_int("15")
    target_type = ("self",)


# 示例2：全方位伤害提升
class ComprehensiveHarmBuff(Buff):
    """
    全方位伤害提升buff
    
    规则文件中的定义：
    def comprehensive_harm
    class buff
    stack 1
    stat harm_level harm_range harm_ready harm_cd harm_radius
    v 3 5 -300 -500 2
    temporary 1
    duration 20
    target_type self
    
    效果：
    - harm_level 增加 3 点（伤害效果大幅提升）
    - harm_range 增加 5 点（射程增加）
    - harm_ready 减少 300 点（前摇时间减少0.3秒）
    - harm_cd 减少 500 点（冷却时间减少0.5秒）
    - harm_radius 增加 2 点（范围增加）
    """
    stack = 1
    stat = ["harm_level", "harm_range", "harm_ready", "harm_cd", "harm_radius"]
    v = [to_int("3"), to_int("5"), to_int("-300"), to_int("-500"), to_int("2")]
    temporary = 1
    duration = to_int("20")
    target_type = ("self",)


# 示例3：快速伤害（专注攻击速度）
class RapidHarmBuff(Buff):
    """
    快速伤害buff - 专注提升攻击速度
    
    规则文件中的定义：
    def rapid_harm
    class buff
    stack 1
    stat harm_ready harm_cd
    percentage -50 -40
    temporary 1
    duration 12
    target_type self
    
    效果：
    - harm_ready 减少 50%（前摇时间大幅减少）
    - harm_cd 减少 40%（冷却时间大幅减少）
    """
    stack = 1
    stat = ["harm_ready", "harm_cd"]
    percentage = [-50, -40]
    temporary = 1
    duration = to_int("12")
    target_type = ("self",)


# 示例4：范围伤害增强
class AreaHarmBuff(Buff):
    """
    范围伤害增强buff
    
    规则文件中的定义：
    def area_harm
    class buff
    stack 1
    stat harm_level harm_radius harm_range
    percentage 30 100 20
    v 1 0 2
    temporary 1
    duration 25
    target_type self
    
    效果：
    - harm_level 增加 30% + 1 点固定值
    - harm_radius 增加 100%（范围翻倍）
    - harm_range 增加 20% + 2 点固定值
    """
    stack = 1
    stat = ["harm_level", "harm_radius", "harm_range"]
    percentage = [30, 100, 20]
    v = [to_int("1"), to_int("0"), to_int("2")]
    temporary = 1
    duration = to_int("25")
    target_type = ("self",)


# 示例5：持续伤害增强（DOT效果）
class ContinuousHarmBuff(Buff):
    """
    持续伤害增强buff
    
    规则文件中的定义：
    def continuous_harm
    class buff
    stack 1
    stat harm_level harm_radius
    dv 1 0.5
    dt 2000
    duration 30
    temporary 0
    target_type self
    
    效果：
    - 每2秒 harm_level 增加 1 点
    - 每2秒 harm_radius 增加 0.5 点
    - 持续30秒，逐渐变强
    """
    stack = 1
    stat = ["harm_level", "harm_radius"]
    dv = [to_int("1"), to_int("0.5")]
    dt = to_int("2")  # 每2秒触发一次
    duration = to_int("30")
    temporary = 0  # 非临时，不会在结束时减去数值
    target_type = ("self",)


# 示例6：平衡型伤害buff（所有属性相同增幅）
class BalancedHarmBuff(Buff):
    """
    平衡型伤害buff - 所有harm属性均匀提升
    
    规则文件中的定义：
    def balanced_harm
    class buff
    stack 1
    stat harm_level harm_range harm_ready harm_cd harm_radius
    v 2
    temporary 1
    duration 18
    target_type self
    
    效果：所有harm属性都增加2点
    """
    stack = 1
    stat = ["harm_level", "harm_range", "harm_ready", "harm_cd", "harm_radius"]
    v = to_int("2")  # 单个值应用到所有属性
    temporary = 1
    duration = to_int("18")
    target_type = ("self",)


# 示例7：主动触发的伤害buff
class CombatHarmBuff(Buff):
    """
    战斗伤害buff - 攻击时触发
    
    规则文件中的定义：
    def combat_harm
    class buff
    stack 1
    stat harm_level harm_cd harm_radius
    v 4 -800 1
    duration 8
    temporary 1
    is_active 1
    mdg_trigger_rate 60
    rdg_trigger_rate 70
    target_type self
    
    效果：
    - 近战攻击时60%概率触发
    - 远程攻击时70%概率触发
    - 触发后8秒内伤害大幅提升
    """
    stack = 1
    stat = ["harm_level", "harm_cd", "harm_radius"]
    v = [to_int("4"), to_int("-800"), to_int("1")]
    duration = to_int("8")
    temporary = 1
    is_active = True
    mdg_trigger_rate = 60
    rdg_trigger_rate = 70
    target_type = ("self",)


if __name__ == "__main__":
    print("伤害Buff示例")
    print("=" * 50)
    
    # 展示各种伤害buff的配置
    buffs = [
        HarmEnhancementBuff,
        ComprehensiveHarmBuff,
        RapidHarmBuff,
        AreaHarmBuff,
        ContinuousHarmBuff,
        BalancedHarmBuff,
        CombatHarmBuff
    ]
    
    for buff_class in buffs:
        print(f"\n{buff_class.__name__}:")
        print(f"  影响属性: {buff_class.stat}")
        
        if hasattr(buff_class, 'percentage') and buff_class.percentage:
            print(f"  百分比增幅: {buff_class.percentage}")
            
        if hasattr(buff_class, 'v'):
            print(f"  固定值增幅: {buff_class.v}")
            
        if hasattr(buff_class, 'dv') and any(val != 0 for val in (buff_class.dv if isinstance(buff_class.dv, list) else [buff_class.dv])):
            print(f"  持续变化: {buff_class.dv}")
            if hasattr(buff_class, 'dt'):
                print(f"  变化间隔: {buff_class.dt / 1000}秒")
                
        print(f"  持续时间: {buff_class.duration / 1000}秒")
        
        if hasattr(buff_class, 'is_active') and buff_class.is_active:
            print(f"  主动触发: 近战{getattr(buff_class, 'mdg_trigger_rate', 0)}% 远程{getattr(buff_class, 'rdg_trigger_rate', 0)}%")
        
        # 展示效果预览
        if isinstance(buff_class.stat, list):
            print("  效果预览:")
            for i, stat in enumerate(buff_class.stat):
                effect_parts = []
                
                # 百分比效果
                if hasattr(buff_class, 'percentage') and buff_class.percentage:
                    if isinstance(buff_class.percentage, list):
                        pct = buff_class.percentage[i] if i < len(buff_class.percentage) else buff_class.percentage[-1]
                    else:
                        pct = buff_class.percentage
                    if pct != 0:
                        effect_parts.append(f"{'+' if pct > 0 else ''}{pct}%")
                
                # 固定值效果
                if hasattr(buff_class, 'v'):
                    if isinstance(buff_class.v, list):
                        v_val = buff_class.v[i] if i < len(buff_class.v) else buff_class.v[-1]
                    else:
                        v_val = buff_class.v
                    if v_val != 0:
                        effect_parts.append(f"{'+' if v_val > 0 else ''}{v_val / 1000}")
                
                # 持续变化效果
                if hasattr(buff_class, 'dv') and buff_class.dv:
                    if isinstance(buff_class.dv, list):
                        dv_val = buff_class.dv[i] if i < len(buff_class.dv) else (buff_class.dv[-1] if buff_class.dv else 0)
                    else:
                        dv_val = buff_class.dv
                    if dv_val != 0:
                        dt_sec = getattr(buff_class, 'dt', 1000) / 1000
                        effect_parts.append(f"{'+' if dv_val > 0 else ''}{dv_val / 1000}/每{dt_sec}秒")
                
                effect_desc = " + ".join(effect_parts) if effect_parts else "无变化"
                print(f"    {stat}: {effect_desc}") 