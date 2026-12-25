"""Classic RTS skill settlement: every named skill has an effect, and the
new engine executors (heal/emp/purge/cleanse/blink/pull/chain/burn_mana/
consume/steal/dark_ritual/debuffs_area) settle correctly on stubs."""
import os
import sys
import types

import pytest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
_saved = sys.argv
sys.argv = [sys.argv[0]]
try:
    import soundrts.options  # noqa: F401
finally:
    sys.argv = _saved

from soundrts import definitions
from soundrts.definitions import rules
from soundrts.lib import resource
from soundrts.lib.nofloat import PRECISION

res = resource.res

SKILLS_WITH_EFFECT = {
    "starcraft1": ["sc1_irradiate", "sc1_emp_shockwave", "sc1_dark_swarm",
                   "sc1_stim_pack", "sc1_restoration", "sc1_stasis", "sc1_psi_storm"],
    "starcraft2": ["sc2_stimpack", "sc2_scan", "sc2_yamato", "sc2_blink",
                   "sc2_force_field", "sc2_chronoboost", "sc2_spawn_larva",
                   "sc2_fungal_growth", "sc2_emp_round", "sc2_steady_targeting",
                   "sc2_auto_turret", "sc2_time_warp", "sc2_spawn_locusts",
                   "sc2_parasitic_bomb", "sc2_abduct", "sc2_psionic_storm"],
    "warcraft1": ["wc1_holy_light", "wc1_fireball", "wc1_summon_elemental",
                  "wc1_summon_daemon"],
    "warcraft2": ["wc2_lightning", "wc2_fireball", "wc2_holy_light"],
    "warcraft3": ["wc3_holy_light", "wc3_divine_shield", "wc3_lightning_bolt",
                  "wc3_wind_walk", "wc3_death_coil", "wc3_death_pact",
                  "wc3_raise_dead", "wc3_mana_burn", "wc3_entangling_roots",
                  "wc3_slow", "wc3_brilliance", "wc3_spell_steal",
                  "wc3_healing_ward", "wc3_stasis_trap", "wc3_dis_enchant",
                  "wc3_ancestral_spirit", "wc3_curse", "wc3_amplify_magic",
                  "wc3_faerie_fire", "wc3_cyclone", "wc3_blizzard",
                  "wc3_summon_water_elemental", "wc3_chain_lightning",
                  "wc3_frost_nova", "wc3_dark_ritual", "wc3_force_of_nature",
                  "wc3_scout", "wc3_farseye"],
}

# Dynamic: every class skill in each mod must declare an effect.
import re as _re


def _all_skill_names(mod):
    import os as _os
    base = _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.dirname(__file__))), "mods", mod, "rules.txt")
    try:
        with open(base, encoding="utf-8") as _f:
            txt = _f.read()
    except Exception:
        return []
    names = []
    for m in _re.finditer(r"^def (\S+)\s*\n\s*class skill", txt, _re.M):
        names.append(m.group(1))
    return names
@pytest.fixture(autouse=True)
def _restore():
    old = res.mods
    yield
    res.set_mods(old)


@pytest.mark.parametrize("mod", sorted(SKILLS_WITH_EFFECT))
def test_named_skills_all_have_effects(mod):
    res.set_mods(mod)
    names = _all_skill_names(mod) or SKILLS_WITH_EFFECT[mod]
    for name in names:
        effect = definitions.rules.get(name, "effect")
        assert effect, (mod, name, "skill has no effect settlement")


def test_summoned_units_exist_and_are_obtainable():
    res.set_mods("starcraft2")
    for name in ("larva", "locust", "auto_turret"):
        assert definitions.rules.unit_class(name) is not None, name
        assert definitions.rules.get_makers(name), name
    res.set_mods("warcraft3")
    for name in ("water_elemental", "treant", "zombie"):
        assert definitions.rules.unit_class(name) is not None, name
        assert definitions.rules.get_makers(name), name
    res.set_mods("warcraft1")
    for name in ("elemental", "daemon"):
        assert definitions.rules.unit_class(name) is not None, name
        assert definitions.rules.get_makers(name), name


class _Player:
    def __init__(self, pid):
        self.id = pid

    def observe(self, _u):
        pass

    def player_is_an_enemy(self, other):
        return other is not None and other is not self and getattr(other, "id", None) != self.id

    def note_combat_with(self, _p):
        pass


def _unit(player, hp=100, hp_max=100, mana=0, mana_max=0, shield_max=0, undead=False, enemy_of=None):
    u = types.SimpleNamespace()
    u.player = player
    u.hp = hp * PRECISION
    u.hp_max = hp_max * PRECISION
    u.mana = mana * PRECISION
    u.mana_max = mana_max * PRECISION
    u.shield = shield_max * PRECISION
    u.shield_max = shield_max * PRECISION
    u.is_undead = undead
    u.is_vulnerable = True
    u.is_a_building = False
    u._buffs = []
    u.x = 0
    u.y = 0
    u.radius = 0
    u.place = types.SimpleNamespace()
    u.died = False

    def die(attacker=None):
        u.died = True
        u.hp = 0

    u.die = die

    def is_an_enemy(other):
        if enemy_of is not None:
            return getattr(other, "player", None) is enemy_of
        return getattr(other, "player", None) is not None and other.player is not player

    u.is_an_enemy = is_an_enemy
    return u


_MINI = """
def t_heal
class skill
effect heal 50 undead_harm 50

def t_emp
class skill
effect emp 3

def t_blink
class skill
effect blink
effect_range 10

def t_pull
class skill
effect pull 8
effect_range 10

def t_chain
class skill
effect chain 10 1 6

def t_burn
class skill
effect burn_mana 30

def t_consume
class skill
effect consume 40 hp

def t_dark
class skill
effect dark_ritual 20

def t_purge
class skill
effect purge

def t_area
class skill
effect debuffs_area 3 t_debuff

def footman
class soldier
"""


def _world(units):
    w = types.SimpleNamespace(time=0, treaty_until_time=0)
    w.get_objects2 = lambda x, y, r, filter=None, skip_cache=True: [u for u in units if filter is None or filter(u)]
    w.get_objects = w.get_objects2
    return w


def test_heal_living_and_undead_harm():
    rules.load(_MINI)
    cls = rules.unit_class("t_heal")
    p1, p2 = _Player("p1"), _Player("p2")
    caster = _unit(p1)
    ally = _unit(p1, hp=40)
    assert cls._execute_heal(caster, ally, _world([])) is True
    assert ally.hp == 90 * PRECISION
    foe = _unit(p2, hp=80, undead=True)
    assert cls._execute_heal(caster, foe, _world([])) is True
    assert foe.hp == 30 * PRECISION


def test_emp_wipes_shield_and_mana():
    rules.load(_MINI)
    cls = rules.unit_class("t_emp")
    p1, p2 = _Player("p1"), _Player("p2")
    caster = _unit(p1, enemy_of=p2)
    foe = _unit(p2, mana=50, mana_max=50, shield_max=40, enemy_of=p1)
    assert cls._execute_emp(caster, foe, _world([foe])) is True
    assert foe.shield == 0 and foe.mana == 0


def test_burn_mana_drains_and_damages():
    rules.load(_MINI)
    cls = rules.unit_class("t_burn")
    p1, p2 = _Player("p1"), _Player("p2")
    caster = _unit(p1)
    foe = _unit(p2, hp=100, mana=50, mana_max=50)
    assert cls._execute_burn_mana(caster, foe, _world([])) is True
    assert foe.mana == 20 * PRECISION
    assert foe.hp == 70 * PRECISION


def test_consume_and_dark_ritual():
    rules.load(_MINI)
    p1 = _Player("p1")
    caster = _unit(p1, hp=50, mana=0, mana_max=100)
    victim = _unit(p1, hp=30)
    assert rules.unit_class("t_consume")._execute_consume(caster, victim, _world([])) is True
    assert victim.died and caster.mana == 40 * PRECISION and caster.hp == 90 * PRECISION
    caster2 = _unit(p1, hp=50, mana=0, mana_max=100)
    ally = _unit(p1, hp=100, mana=10, mana_max=100)
    assert rules.unit_class("t_dark")._execute_dark_ritual(caster2, ally, _world([])) is True
    assert caster2.hp == 30 * PRECISION and ally.mana == 30 * PRECISION


def test_purge_and_area_debuff():
    rules.load(_MINI + "\ndef t_debuff\nclass buff\ntemporary 1\nduration 5\nstack 1\nnegative 1\n")
    p1, p2 = _Player("p1"), _Player("p2")
    caster = _unit(p1, enemy_of=p2)
    foe = _unit(p2, enemy_of=p1)
    added = []
    foe.add_buff = lambda name, author: added.append(name)
    assert rules.unit_class("t_area")._execute_debuffs_area(caster, foe, _world([foe])) is True
    assert added == ["t_debuff"]
    dummy = types.SimpleNamespace(negative=1, type_name="x")
    dummy.stop = lambda unit, expired=False: None
    foe._buffs = [dummy]
    caster2 = _unit(p1)
    assert rules.unit_class("t_purge")._execute_purge(caster2, foe, _world([])) is True
    assert foe._buffs == []


def test_blink_and_pull_move_units():
    rules.load(_MINI)
    p1, p2 = _Player("p1"), _Player("p2")
    place = types.SimpleNamespace()
    place.find_free_space_for = lambda unit, x, y: (x, y)
    caster = _unit(p1)
    caster.place = place
    target = _unit(p1)
    target.place = place
    target.x, target.y = 3 * PRECISION, 0
    moved = []
    caster.move_to = lambda pl, x, y: moved.append((pl, x, y))
    assert rules.unit_class("t_blink")._execute_blink(caster, target, _world([])) is True
    assert moved and moved[0][1] == 3 * PRECISION
    foe = _unit(p2)
    foe.x, foe.y = 5 * PRECISION, 0
    foe.place = place
    foe_moved = []
    foe.move_to = lambda pl, x, y: foe_moved.append((pl, x, y))
    caster.x, caster.y = 0, 0
    assert rules.unit_class("t_pull")._execute_pull(caster, foe, _world([])) is True
    assert foe_moved and foe_moved[0][1] < 5 * PRECISION


def test_chain_jumps_to_nearest():
    rules.load(_MINI)
    p1, p2 = _Player("p1"), _Player("p2")
    caster = _unit(p1, enemy_of=p2)
    a = _unit(p2, hp=100, enemy_of=p1)
    b = _unit(p2, hp=100, enemy_of=p1)
    b.x = 2 * PRECISION
    assert rules.unit_class("t_chain")._execute_chain(caster, a, _world([a, b])) is True
    assert a.hp == 90 * PRECISION and b.hp == 90 * PRECISION


def test_siphon_mana_moves_energy_without_damage():
    rules.load(_MINI + "\ndef t_siphon\nclass skill\neffect siphon_mana 30\n")
    p1, p2 = _Player("p1"), _Player("p2")
    caster = _unit(p1, mana=10, mana_max=100)
    foe = _unit(p2, hp=100, mana=50, mana_max=50)
    assert rules.unit_class("t_siphon")._execute_siphon_mana(caster, foe, _world([])) is True
    assert foe.mana == 20 * PRECISION and caster.mana == 40 * PRECISION
    assert foe.hp == 100 * PRECISION


def test_polymorph_applies_buff_to_non_building_only():
    rules.load(_MINI + "\ndef t_poly\nclass skill\neffect polymorph wc2_polymorphed\n")
    p1, p2 = _Player("p1"), _Player("p2")
    caster = _unit(p1, enemy_of=p2)
    foe = _unit(p2, enemy_of=p1)
    applied = []
    foe.add_buff = lambda name, author: applied.append(name)
    cls = rules.unit_class("t_poly")
    assert cls._execute_polymorph(caster, foe, _world([])) is True
    assert applied == ["wc2_polymorphed"]
    foe.is_a_building = True
    applied.clear()
    assert cls._execute_polymorph(caster, foe, _world([])) is False
    assert applied == []


def test_harm_target_trailing_debuff_and_damage_taken_scaling():
    rules.load(_MINI + "\ndef t_strike\nclass skill\neffect harm_target 10 t_mark\n")
    p1, p2 = _Player("p1"), _Player("p2")
    caster = _unit(p1, enemy_of=p2)
    foe = _unit(p2, hp=100, enemy_of=p1)
    applied = []
    foe.add_buff = lambda name, author: applied.append(name)
    # +50% damage taken marker scales the direct hit from 10 to 15.
    foe._buffs = [types.SimpleNamespace(damage_taken_percent=50)]
    assert rules.unit_class("t_strike")._execute_harm_target(caster, foe, _world([])) is True
    assert foe.hp == 85 * PRECISION
    assert applied == ["t_mark"]


def test_plural_aura_buffs_refresh_multiple_buffs():
    from soundrts import world_aura

    applied = []
    ally = types.SimpleNamespace(
        hp=100 * PRECISION, player=_Player("p1"), x=0, y=0,
        add_buff=lambda name, author: applied.append(name),
    )
    building = types.SimpleNamespace(
        hp=100 * PRECISION, x=0, y=0, aura_radius=6,
        aura_buffs=("devotion", "brilliance"), aura_buff="",
        aura_enemy=0, aura_include_self=0, aura_target_types=(),
        aura_heal_level=0,
    )
    world = types.SimpleNamespace(players=[types.SimpleNamespace(units=[building, ally])])
    building.world = world
    building.is_an_enemy = lambda other: False
    assert world_aura.is_aura_building(building) is True
    world_aura.apply_building_aura(building)
    assert applied == ["devotion", "brilliance"]


def test_new_canonical_skills_have_effects_and_users():
    import os as _os
    import re as _re

    root = _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
    expectations = {
        "warcraft3": ["wc3_thunder_clap", "wc3_storm_bolt", "wc3_avatar",
                      "wc3_roar", "wc3_frost_armor", "wc3_lightning_shield",
                      "wc3_cripple", "wc3_siphon_mana", "wc3_dispel"],
        "starcraft2": ["sc2_corruption", "sc2_seeker_missile", "sc2_lock_on",
                       "sc2_feedback", "sc2_guardian_shield", "sc2_blinding_cloud",
                       "sc2_neural_parasite", "sc2_transfuse", "sc2_corrosive_bile",
                       "sc2_oracle_pulsar", "sc2_oracle_revelation", "sc2_tempest_disruption"],
        "starcraft1": ["sc1_lockdown", "sc1_optical_flare", "sc1_plague", "sc1_feedback",
                       "sc1_mind_control", "sc1_maelstrom", "sc1_recall",
                       "sc1_disruption_web", "sc1_ensnare", "sc1_spawn_broodlings",
                       "sc1_yamato", "sc1_scanner_sweep", "sc1_nuke"],
        "warcraft2": ["wc2_polymorph", "wc2_blizzard", "wc2_bloodlust", "wc2_haste",
                      "wc2_slow", "wc2_invisibility", "wc2_heal", "wc2_raise_dead",
                      "wc2_death_coil", "wc2_eye_of_kilrogg"],
        "warcraft1": ["wc1_paralyze", "wc1_invisibility", "wc1_heal",
                      "wc1_raise_dead", "wc1_death_spell"],
    }
    for mod, skills in expectations.items():
        res.set_mods(mod)
        with open(_os.path.join(root, "mods", mod, "rules.txt"), encoding="utf-8") as _f:
            txt = _f.read()
        for name in skills:
            assert definitions.rules.get(name, "effect"), (mod, name)
            assert _re.search(rf"can_use_tech[^\n]*\b{_re.escape(name)}\b", txt), (mod, name)
