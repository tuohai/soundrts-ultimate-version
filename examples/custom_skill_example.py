"""
自定义技能示例
演示如何使用新的通用技能系统创建自定义技能
"""

from soundrts.worldskill import Skill
from soundrts.lib.nofloat import PRECISION


class HealingLight(Skill):
    """治疗之光技能 - 治疗目标单位"""
    
    # 技能基本属性
    mana_cost = 30
    effect_range = 5 * PRECISION
    effect_target = ["ask"]  # 需要选择目标
    cooldown = 5000  # 5秒冷却时间
    
    @classmethod
    def is_cast_necessary(cls, caster, target=None):
        """检查是否需要释放治疗技能"""
        if not target:
            return False
        
        # 只能对友方单位使用
        if caster.is_an_enemy(target):
            return False
            
        # 目标必须受伤
        if not hasattr(target, 'hp') or target.hp >= target.hp_max:
            return False
            
        return True
    
    @classmethod
    def execute_skill(cls, caster, target=None, world=None):
        """执行治疗技能"""
        if not target or not hasattr(target, 'hp'):
            return False
        
        # 计算治疗量（基于施法者的法力值）
        heal_amount = min(50, caster.mana // 2)
        
        # 执行治疗
        old_hp = target.hp
        target.hp = min(target.hp + heal_amount, target.hp_max)
        actual_heal = target.hp - old_hp
        
        # 播放治疗效果音效
        target.notify("healed")
        
        # 在目标位置创建治疗特效
        if world:
            try:
                from soundrts.worldeffect import Effect
                effect = Effect(caster.player, target.place, target.x, target.y)
                effect.decay = 2000  # 2秒后消失
                # 可以添加更多特效属性
            except:
                pass  # 如果创建特效失败，不影响治疗效果
        
        return actual_heal > 0


class FireballSpell(Skill):
    """火球术技能 - 对目标区域造成伤害"""
    
    # 技能基本属性
    mana_cost = 40
    effect_range = 8 * PRECISION
    effect_radius = 2 * PRECISION  # 爆炸半径
    effect_target = ["ask"]
    cooldown = 3000  # 3秒冷却时间
    
    @classmethod
    def is_cast_necessary(cls, caster, target=None):
        """火球术总是可以释放"""
        return target is not None
    
    @classmethod
    def execute_skill(cls, caster, target=None, world=None):
        """执行火球术技能"""
        if not target or not world:
            return False
        
        # 获取目标位置
        target_x, target_y = target.x, target.y
        target_place = target.place
        
        # 寻找爆炸范围内的所有单位
        affected_units = world.get_objects(
            target_x, target_y, cls.effect_radius,
            filter=lambda x: hasattr(x, 'hp') and x.is_vulnerable
        )
        
        damage_dealt = False
        base_damage = 80
        
        for unit in affected_units:
            # 计算距离衰减
            from soundrts.lib.nofloat import int_distance
            distance = int_distance(target_x, target_y, unit.x, unit.y)
            
            # 距离越远伤害越低
            damage_multiplier = max(0.3, 1.0 - (distance / cls.effect_radius))
            actual_damage = int(base_damage * damage_multiplier)
            
            # 对敌方单位造成伤害
            if caster.is_an_enemy(unit):
                unit.receive_damage(actual_damage, caster)
                damage_dealt = True
            # 对友方单位造成较少伤害（友军伤害）
            elif unit != caster:
                friendly_damage = actual_damage // 4
                unit.receive_damage(friendly_damage, caster)
        
        # 创建爆炸特效
        if world and target_place:
            try:
                from soundrts.worldeffect import Effect
                explosion = Effect(caster.player, target_place, target_x, target_y)
                explosion.harm_level = base_damage
                explosion.harm_target_type = ["ground", "air"]
                explosion.decay = 1500  # 1.5秒后消失
            except:
                pass
        
        # 播放爆炸音效
        if target_place:
            target_place.notify("explosion")
        
        return True


class BlinkTeleport(Skill):
    """闪烁传送技能 - 瞬间移动到目标位置"""
    
    mana_cost = 25
    effect_range = 10 * PRECISION
    effect_target = ["ask"]
    cooldown = 8000  # 8秒冷却时间
    
    @classmethod
    def is_cast_necessary(cls, caster, target=None):
        """检查是否可以传送"""
        if not target:
            return False
        
        # 不能传送到当前位置
        if hasattr(target, 'place') and target.place == caster.place:
            return False
        
        # 检查目标位置是否可以接纳该单位
        target_place = getattr(target, 'place', target)
        if not target_place.can_receive(caster.airground_type):
            return False
        
        return True
    
    @classmethod
    def execute_skill(cls, caster, target=None, world=None):
        """执行传送技能"""
        if not target:
            return False
        
        # 获取目标位置
        target_place = getattr(target, 'place', target)
        
        # 寻找目标位置的空闲空间
        x, y = target_place.find_free_space(
            caster.airground_type, 
            target.x if hasattr(target, 'x') else target_place.x,
            target.y if hasattr(target, 'y') else target_place.y
        )
        
        if x is None:
            return False  # 没有空间
        
        # 在原位置创建传送特效
        old_place = caster.place
        if old_place:
            try:
                from soundrts.worldeffect import Effect
                teleport_out = Effect(caster.player, old_place, caster.x, caster.y)
                teleport_out.decay = 1000
            except:
                pass
        
        # 执行传送
        caster.move_to(target_place, x, y)
        
        # 在新位置创建传送特效
        try:
            from soundrts.worldeffect import Effect
            teleport_in = Effect(caster.player, target_place, x, y)
            teleport_in.decay = 1000
        except:
            pass
        
        # 播放传送音效
        caster.notify("teleported")
        
        return True


# 使用示例：
# 在规则文件中定义技能
"""
; 治疗之光技能
healing_light class HealingLight
healing_light title 治疗之光
healing_light description 治疗友方单位，恢复其生命值

; 火球术技能  
fireball_spell class FireballSpell
fireball_spell title 火球术
fireball_spell description 对目标区域造成火焰伤害

; 闪烁传送技能
blink_teleport class BlinkTeleport  
blink_teleport title 闪烁
blink_teleport description 瞬间移动到目标位置

; 然后在单位定义中添加技能
wizard can_use healing_light fireball_spell blink_teleport
""" 