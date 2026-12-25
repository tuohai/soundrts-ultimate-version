import os
import re

from soundrts.lib.nofloat import square_of_distance, to_int
from soundrts.worldorders import UseOrder, ORDERS_DICT

from .ai_brain import (
    assign_attack_groups_with_home,
    choose_utility_goal,
    combat_enemies,
    inject_counter_pairs,
    iter_known_enemies,
    parse_get_pairs,
    reorder_get_pairs,
    sees_enemy_type,
)
from .definitions import filter_ai_executable_plan, get_ai, parse_ai_start_settings, rules
from .lib.log import exception, info, warning
from . import world_ai_economy as _ai_economy
from .world_build_rules import (
    building_can_operate,
    effective_can_train,
    is_addon_type,
    requires_build_field_type,
)
from .worldplayercomputer_sc_build import (
    build_worker_count,
    choose_build_target,
    choose_house_build_target,
    choose_near_water_build_target,
    ensure_field_provider_before_build,
    find_train_host,
    maintain_terran_recombine,
    resolve_build_target,
    worker_can_build,
    worker_can_repair,
)
from .worldplayercomputer_water import (
    find_amphibious_crossing,
    is_land_shore,
    is_passable_land,
    movement_target_for_unit,
    path_plane,
    water_neighbors_of_land,
)
from .version import IS_DEV_VERSION
from .worldupgrade.base import is_an_upgrade
from .worldplayerbase import Player
from .worldresource import Deposit
from .worldunit import BuildingSite
from .worldunit import Soldier
from .worldunit import Worker

_PROD_ORDER_KEYWORDS = frozenset(
    ("build", "train", "upgrade_to", "research", "advance")
)

#: Use the dedicated reachability search (``Square.can_reach``) instead of
#: the full pathfinding A* when the AI only needs to know *whether* a unit
#: can walk to a destination.  The two agree on every query (verified by
#: ``_tools/test_can_reach_diff.py``); the reachability search is cheaper
#: because it neither mutates the shared world graph nor reconstructs the
#: path.  Set ``SOUNDRTS_LEGACY_CAN_REACH=1`` to fall back to the old
#: path (used for A/B measurements).
_USE_CAN_REACH = os.environ.get(
    "SOUNDRTS_LEGACY_CAN_REACH", ""
).strip().lower() not in ("1", "true", "yes")


def _order_keyword(order):
    """Return the keyword of an order, tolerating raw command lists.

    Orders are normally :class:`Order` objects exposing ``keyword``, but the
    engine (and some tests) keep the raw command list ``["go", "x"]`` around.
    """
    kw = getattr(order, "keyword", None)
    if kw:
        return kw
    if isinstance(order, (list, tuple)) and order:
        first = order[0]
        if isinstance(first, str):
            return first
    return None


def _order_keywords(orders):
    """Return the set of keywords for a list of orders (raw lists allowed)."""
    return {
        kw
        for kw in (_order_keyword(o) for o in orders or ())
        if kw is not None
    }
_PLAY_PROD_MEMO_PREFIXES = frozenset(
    (
        "nbprod",
        "futurenb",
        "pending_makers",
        "plan_wood",
        "plan_expensive_wood",
        "plan_next",
        "first_startable",
        "has_startable",
        "wood_below",
        "defer_token",
        "unmet_phases_type",
        "trainer_food",
        "low_thr",
        "age_missing",
        "keep_farms",
        "saving_food",
        "plan_prod_types",
        "upgrade_set",
    )
)


def value_as_an_explorer(u):
    air = 1 if u.airground_type == "air" else 0
    # Combat flyers beat air transports of the same speed; transports still beat ground.
    not_air_ferry = 0 if air and getattr(u, "transport_capacity", 0) > 0 else 1
    return ((air, not_air_ferry, u.speed, u.hp), u.id)


def is_ground_worker(unit):
    """Land peasants only — excludes boat and other water/air workers."""
    if not isinstance(unit, Worker):
        return False
    return getattr(unit, "airground_type", "ground") == "ground"


def is_land_economy_worker(unit):
    """Peasants that work the land economy (ground or flying), not boats.

    CrazyMod elemental fairies (``fee``) fly but still mine, build, and are
    the faction's only worker. Treating them as non-workers made the AI
    ``get`` the first ground villager in the rules (``serf``) and then
    recurse through ``keep`` / ``castle``.
    """
    if not isinstance(unit, Worker):
        return False
    return getattr(unit, "airground_type", "ground") != "water"


def is_water_worker(unit):
    """Water gatherers (e.g. boat) — not used for land economy."""
    if not isinstance(unit, Worker):
        return False
    return getattr(unit, "airground_type", "ground") == "water"


class Computer(Player):

    is_computer_player = True

    # the AI might need a longer memory than the player
    memory_duration = 36000000  # 36000 seconds of world time
    _sensible_building = None

    # Tunable parameters, overridable per AI from ai.txt (see _follow_plan).
    _target_townhalls = 0  # extra bases to maintain (ai.txt: "expand <n>")
    _attack_ratio = 180  # % of enemy menace needed to attack ("attack_ratio")
    # % of the enemy menace on the route that a hidden-base strike group must
    # match before it is committed.  Blizzard never sends a single unit at a
    # hidden base: the strike group (``TaskForce``) is massed first, so the
    # group's combat strength has to be able to take the route.  100 means
    # "at least as strong as the biggest enemy group on the way".
    _hidden_strike_force_ratio = 100
    # Minimum number of combat units the AI must field before it may spend
    # gold on pure-defense buildings (laser towers).  Blizzard's AI builds
    # its army first and only then adds static defense; crazyMod's robot
    # script asked for 35 laser towers first and ended the match with no
    # army at all.
    _hidden_strike_force_min_units = 8
    counter_skill = 100  # 0-100: how well units use mdg_vs/rdg_vs ("counter_skill")
    # One-shot ai.txt multipliers (100 = normal). See parse_ai_start_settings.
    ai_train_time_percent = 100
    ai_research_time_percent = 100
    ai_build_time_percent = 100
    ai_gather_time_percent = 100
    ai_unit_hp_percent = 100
    _wait_deadline = None  # internal state for the "wait <seconds>" command
    # "plan" = historic sequential script; "adaptive"/"utility"/"tree" =
    # scout-aware get order plus per-tick hand picking via the selector tree.
    _ai_brain = "plan"
    _attacked_this_play = False
    _utility_goal = None
    _scout_sequence_started = None

    def __init__(self, world, client):
        self._attacked_places = []
        self._orders = {}
        self._previous_choose = {}
        self.neutral = client.neutral
        Player.__init__(self, world, client)
        self.set_ai(client.AI_type)

    def __repr__(self):
        return "Computer(%s)" % self.client

    def init_position(self, parsed_start):
        # Apply ai.txt multipliers before map starting units spawn (unit_hp).
        self._apply_ai_multipliers()
        super().init_position(parsed_start)
        self._apply_ai_start_settings()

    def _apply_ai_multipliers(self):
        """Load train/research/build/gather_time / unit_hp from ai.txt onto this player."""
        if self.AI_type == "timers" or self.neutral:
            return
        script_name = self.faction_ai_type(self.AI_type)
        *_, train_time, research_time, build_time, gather_time, unit_hp = (
            parse_ai_start_settings(script_name)
        )
        self.ai_train_time_percent = train_time
        self.ai_research_time_percent = research_time
        self.ai_build_time_percent = build_time
        self.ai_gather_time_percent = gather_time
        self.ai_unit_hp_percent = unit_hp

    def _default_start_place(self):
        for u in self.units:
            place = getattr(u, "place", None)
            if place is not None:
                return place
        try:
            start_index = (self.number - 1) if self.number is not None else 0
            if 0 <= start_index < len(self.world.starting_squares):
                sq = self.world.starting_squares[start_index]
                return self.world.grid.get(sq)
        except Exception:
            pass
        squares = getattr(self.world, "squares", None)
        if squares:
            return squares[0]
        return None

    def _apply_ai_start_settings(self):
        if self.AI_type == "timers" or self.neutral:
            return
        script_name = self.faction_ai_type(self.AI_type)
        (
            resource_bonus,
            unit_tokens,
            population_bonus,
            train_time,
            research_time,
            build_time,
            gather_time,
            unit_hp,
        ) = parse_ai_start_settings(script_name)
        self.ai_train_time_percent = train_time
        self.ai_research_time_percent = research_time
        self.ai_build_time_percent = build_time
        self.ai_gather_time_percent = gather_time
        self.ai_unit_hp_percent = unit_hp
        if resource_bonus:
            for index, qty in enumerate(resource_bonus):
                if not qty or index >= len(self.resources):
                    continue
                self.resources[index] += qty
                self.stats.add("gathered", index, qty)
        if unit_tokens:
            self._apply_ai_start_units(unit_tokens)
        if population_bonus:
            self.population += population_bonus

    def _apply_ai_start_units(self, unit_tokens):
        place = self._default_start_place()
        if place is None:
            warning("AI starting_units: no start place for %s", self.AI_type)
            return
        multiplicator = 1
        for token in unit_tokens:
            if token.startswith("-"):
                self.forbidden_techs.append(token[1:])
                multiplicator = 1
            elif re.match("^[0-9]+$", token):
                multiplicator = int(token)
            else:
                type_name = self.equivalent(token)
                unit_cls = rules.unit_class(type_name)
                if unit_cls is None:
                    warning("AI starting_units: unknown unit '%s' (in ai.txt)", token)
                    multiplicator = 1
                    continue
                if is_an_upgrade(unit_cls):
                    if unit_cls.type_name not in self.upgrades:
                        self.upgrades.append(unit_cls.type_name)
                else:
                    for _ in range(multiplicator):
                        self.add_unit(unit_cls, place)
                multiplicator = 1

    @property
    def is_cpu_intensive(self):
        return self.AI_type != "timers"

    @property
    def smart_units(self):
        return self.AI_type != "timers"

    def faction_ai_type(self, ai_type):
        if rules.get(self.faction, ai_type):
            result = rules.get(self.faction, ai_type)[0]
        else:
            result = ai_type
        return result

    def set_ai(self, ai_type):
        self.AI_type = ai_type
        if self.AI_type != "timers":
            self._plan = filter_ai_executable_plan(
                get_ai(self.faction_ai_type(ai_type))
            )
            # set or reset default values
            self._line_nb = 0
            self.watchdog = 0
            self.constant_attacks = 0
            self.research = 0
            # tunable economy / aggression parameters (overridable from ai.txt)
            self.nb_workers_to_get = type(self).nb_workers_to_get
            self._target_townhalls = type(self)._target_townhalls
            self._attack_ratio = type(self)._attack_ratio
            self.counter_skill = type(self).counter_skill
            self.ai_train_time_percent = type(self).ai_train_time_percent
            self.ai_research_time_percent = type(self).ai_research_time_percent
            self.ai_build_time_percent = type(self).ai_build_time_percent
            self.ai_gather_time_percent = type(self).ai_gather_time_percent
            self.ai_unit_hp_percent = type(self).ai_unit_hp_percent
            self._wait_deadline = None
            self._ai_brain = type(self)._ai_brain
            if ai_type in ("expert", "nightmare"):
                self._ai_brain = "adaptive"
            self._attacked_this_play = False
            self._utility_goal = None
            self._scout_sequence_started = None
            # Dedicated draw counter for the plan's ``goto_random`` lines.
            #
            # ``goto_random`` used to draw from ``world.random``, the shared
            # simulation stream.  How many numbers that stream has consumed by
            # the time the draw happens depends on what the AI did before --
            # and a villager that explores (or does not) shifts it by a
            # couple of draws.  The AI therefore got a *different opening
            # plan* depending on whether its villagers had explored, and each
            # branch demands a different army before it commits:
            #
            #     very_early_rush -> get 3 peasant 1 footman
            #     early_rush      -> get 4 peasant 5 footman
            #     rush            -> get 9 peasant 5 footman
            #     phase2          -> get 9 peasant 15 archer
            #
            # On res/multi/jl1 that made the first attack land at ~8 min or
            # at ~13 min for no visible reason.  The branch is now drawn from
            # a dedicated stream keyed on the match seed and the player's
            # identity, so it depends on neither.
            #
            # The stream is kept as a plain integer (not a ``random.Random``
            # object) so that it is a value: copying a player copies the
            # stream by value instead of sharing one mutable object.
            self._plan_draw = 0
            self._update_effect_users_and_workers()  # required by some tests

    def _plan_random_seed(self):
        """Seed of the dedicated ``goto_random`` stream.

        It is derived from the match seed and the player's own identity, so
        it is stable across a match and independent of how many draws the
        shared simulation stream has already consumed.  Two AIs in the same
        game get different streams (they must not open with the same plan),
        and the same AI on the same map and seed always gets the same plan.
        """
        world = getattr(self, "world", None)
        seed = getattr(world, "seed", None) if world is not None else None
        if seed is None:
            seed = getattr(world, "_seed", 0) if world is not None else 0
        try:
            seed = int(seed)
        except (TypeError, ValueError):
            seed = 0
        return (seed * 1000003 + int(getattr(self, "id", 0) or 0)) & 0xFFFFFFFF

    def _plan_random_choice(self, options):
        """Pick one of *options* from the AI's own deterministic stream.

        The stream is a small integer state advanced by one step per draw,
        so it is trivially copyable by the snapshot machinery and cannot be
        perturbed by anything the rest of the simulation does.
        """
        options = list(options)
        if not options:
            return None
        state = getattr(self, "_plan_draw", None)
        if state is None:
            state = 0
        # A cheap integer hash (xorshift-style) so that consecutive draws
        # do not simply walk the option list.
        state = (state * 1103515245 + self._plan_random_seed() + 12345) & 0x7FFFFFFF
        state ^= (state >> 13)
        state = (state * 2654435761) & 0xFFFFFFFF
        self._plan_draw = (state + 1) & 0xFFFFFFFF
        return options[state % len(options)]

    _previous_linechange = 0
    __line_nb = 0
    ##    _prev_line_nb = None

    def get_line_nb(self):
        return self.__line_nb

    def set_line_nb(self, value):
        if value != self.__line_nb:
            self._previous_linechange = self.world.time
        self.__line_nb = value

    _line_nb = property(get_line_nb, set_line_nb)

    def _follow_plan(self):
        if not self._plan:
            return
        if self._watchdog_should_wait():
            # Pause the stuck-line timer while the current get is still
            # completable (dark-age eco, age click, unpaid workshop, ram wood).
            self._previous_linechange = self.world.time
        elif (
            self.watchdog
            and self.world.time > self._previous_linechange + self.watchdog * 1000
        ):
            self._line_nb += 1
        self._line_nb %= len(self._plan)
        line = self._plan[self._line_nb]
        cmd = line.split()
        if cmd:
            if cmd[0] == "goto":
                self._plan_goto(cmd[1] if len(cmd) > 1 else "")
            elif cmd[0] == "label":
                self._line_nb += 1
                info(cmd[1])
            elif cmd[0] == "goto_random":
                # Draw from the AI's own stream, not the shared simulation
                # stream: the branch must not depend on what the AI (or any
                # other player) happened to do before.  See
                # ``Computer.set_ai`` for the full explanation.
                dest = self._plan_random_choice(cmd[1:])
                if dest is None:
                    self._line_nb += 1
                elif "label " + dest in self._plan:
                    self._line_nb = self._plan.index("label " + dest)
                else:
                    warning("goto_random: label not found: %s", dest)
                    self._line_nb += 1
            elif cmd[0] == "if_enemy":
                self._plan_if_enemy(cmd, negate=False)
            elif cmd[0] == "if_not_enemy":
                self._plan_if_enemy(cmd, negate=True)
            elif cmd[0] == "if_attacked":
                self._plan_if_attacked(cmd)
            elif cmd[0] == "brain":
                if len(cmd) > 1 and cmd[1] in ("plan", "adaptive", "utility", "tree"):
                    self._ai_brain = cmd[1]
                else:
                    warning(
                        "brain: expected 'plan', 'adaptive', 'utility' or 'tree' (in ai.txt)"
                    )
                self._line_nb += 1
            elif cmd[0] == "attack":
                self.constant_attacks = 1
                self._line_nb += 1
            elif cmd[0] in ("watchdog", "constant_attacks", "research"):
                setattr(self, cmd[0], int(cmd[1]))
                self._line_nb += 1
            elif cmd[0] in ("workers", "expand", "attack_ratio", "counter_skill"):
                if len(cmd) > 1 and re.match("^[0-9]+$", cmd[1]):
                    value = int(cmd[1])
                    if cmd[0] == "workers":
                        self.nb_workers_to_get = value
                    elif cmd[0] == "expand":
                        self._target_townhalls = value
                    elif cmd[0] == "counter_skill":
                        self.counter_skill = max(0, min(100, value))
                    else:  # attack_ratio
                        self._attack_ratio = max(1, value)
                else:
                    warning("%s: expected a number (in ai.txt)", cmd[0])
                self._line_nb += 1
            elif cmd[0] == "wait":
                # Stay on this line until the delay (in seconds) has elapsed.
                # A non-zero "watchdog" still overrides it as a safety net.
                if self._wait_deadline is None:
                    seconds = (
                        int(cmd[1])
                        if len(cmd) > 1 and re.match("^[0-9]+$", cmd[1])
                        else 0
                    )
                    self._wait_deadline = self.world.time + seconds * 1000
                if self.world.time >= self._wait_deadline:
                    self._wait_deadline = None
                    self._line_nb += 1
            elif cmd[0] == "get":
                done = True
                saving_for_feudal = self._saving_food_for_age()
                pairs = parse_get_pairs(cmd[1:])
                if (
                    self._uses_scout_brain()
                    and self._counter_skill_level() > 0
                ):
                    enemies = iter_known_enemies(self)
                    fighters = combat_enemies(enemies)
                    if fighters:
                        pairs = inject_counter_pairs(
                            pairs,
                            fighters,
                            self._owned_trainable_type_names(),
                            equivalent=self.equivalent,
                            is_army=self._token_is_army_for_inject,
                        )
                        pairs = reorder_get_pairs(
                            pairs, fighters, equivalent=self.equivalent
                        )
                for n, w in pairs:
                    # After mod ``clear``, ai.txt must name types that exist
                    # in the mod (militia / aoe_archer / …). Unknown names
                    # warn — do not silently map base aliases via race table.
                    if rules.unit_class(w) is not None:
                        name = self.equivalent(w)
                        # Already-owned tokens must complete, otherwise a
                        # hall/worker opener (crazyMod ``get chatelet 10
                        # serf``) never leaves the line while soldier-hold
                        # defers the hall to bank for later barracks.
                        if self.nb(name) >= n:
                            continue
                        # 资源不足以训练部队时，不要把钱花在纯防御塔上
                        # （crazyMod z5：机器人把 56 万金币花在 35 座
                        # tour_laser 上，结果一个兵都没有，隐形基地永远
                        # 打不掉）。这里**跳过**该 token（不阻塞这一行），
                        # 让 AI 计划继续往下走到真正需要造兵的那一行 ——
                        # 如果像普通 defer 那样 ``done = False``，整个
                        # get 行会被卡死，AI 再也不造任何兵（seed=7 回归）。
                        if self._defense_building_deferred_for_need(name):
                            continue
                        if self._defer_plan_get_token(
                            name, saving_for_feudal=saving_for_feudal
                        ):
                            # The maker building still has to go up: the AoE2
                            # barracks is a *dark-age* building (175 wood, only
                            # needs the town center), and the militia it
                            # trains is exactly what the feudal wave wants.
                            # Skipping it while saving for the age-up meant
                            # the AI never got a barracks and never trained
                            # a soldier (jl3: no barracks by 20 minutes).
                            self._ensure_plan_production_building(name)
                            done = False
                            continue
                        if not self.get(n, w):
                            done = False
                    else:
                        warning("get: unknown unit: '%s' (in ai.txt)", w)
                if done:
                    self._line_nb += 1
            else:
                warning("unknown command: '%s' (in ai.txt)", cmd[0])
                self._line_nb += 1

    def _plan_goto(self, dest):
        """Jump like ``goto``; on a bad destination, advance one line."""
        if not dest:
            warning("goto: wrong destination: %s", dest)
            self._line_nb += 1
            return
        if re.match("^[+-][0-9]+$", dest):
            self._line_nb += int(dest)
        elif "label " + dest in self._plan:
            self._line_nb = self._plan.index("label " + dest)
        elif re.match("^[0-9]+$", dest):
            self._line_nb = int(dest)
        else:
            warning("goto: wrong destination: %s", dest)
            self._line_nb += 1

    def _plan_if_goto(self, cmd, matched):
        """``if_* … goto <dest>``: jump when *matched*, else next line."""
        if len(cmd) < 2:
            warning("%s: missing destination (in ai.txt)", cmd[0])
            self._line_nb += 1
            return
        # if_attacked goto L  |  if_enemy TYPE goto L
        if cmd[0] == "if_attacked":
            if len(cmd) < 3 or cmd[1] != "goto":
                warning("if_attacked: expected 'goto <label>' (in ai.txt)")
                self._line_nb += 1
                return
            dest = cmd[2]
        else:
            if len(cmd) < 4 or cmd[2] != "goto":
                warning("%s: expected '<type> goto <label>' (in ai.txt)", cmd[0])
                self._line_nb += 1
                return
            dest = cmd[3]
        if matched:
            self._plan_goto(dest)
        else:
            self._line_nb += 1

    def _plan_if_enemy(self, cmd, negate=False):
        type_name = cmd[1] if len(cmd) > 1 else ""
        seen = bool(type_name) and sees_enemy_type(self, type_name)
        self._plan_if_goto(cmd, (not seen) if negate else seen)

    def _plan_if_attacked(self, cmd):
        self._plan_if_goto(cmd, bool(getattr(self, "_attacked_this_play", False)))

    def _uses_scout_brain(self):
        return getattr(self, "_ai_brain", "plan") in ("adaptive", "utility", "tree")

    def _home_base_places(self):
        """Squares with a town hall (or equivalent), even if quiet."""
        home = []
        seen_home = set()
        try:
            names = self._main_base_type_names() or ()
        except Exception:
            return []
        for name in names:
            for u in getattr(self, "units", ()) or ():
                if getattr(u, "type_name", None) != name:
                    continue
                place = getattr(u, "place", None)
                if place is None:
                    continue
                pid = id(place)
                if pid in seen_home:
                    continue
                seen_home.add(pid)
                home.append(place)
        home.sort(key=lambda p: getattr(p, "id", 0))
        return home

    def _home_threatened_places(self):
        """Town-hall squares that currently have a known enemy."""
        home = self._home_base_places()
        if not home:
            return []
        home_set = set(home)
        threatened = []
        seen = set()
        for enemy in iter_known_enemies(self):
            place = getattr(enemy, "place", None)
            if place is None or place not in home_set:
                continue
            pid = id(place)
            if pid in seen:
                continue
            seen.add(pid)
            threatened.append(place)
        threatened.sort(key=lambda p: getattr(p, "id", 0))
        return threatened

    def _apply_utility_combat(self):
        """Use the scored goal to pick attack / turtle this tick."""
        goal = getattr(self, "_utility_goal", "produce")
        # A revealed invisible enemy building is a concrete target: the
        # regular attack machinery can send the army there and finish it.
        # It takes priority over the generic goals, otherwise the hidden
        # base is never destroyed and the match deadlocks.
        hidden_places = self._hidden_enemy_attack_places()
        if hidden_places:
            # 暴雪等价机制：按寻路平面分别判定谁可以推进（见
            # ``_hidden_enemy_committed_strike_units``）。
            _strike_units = self._hidden_enemy_committed_strike_units()
            if _strike_units:
                self._eventually_attack(hidden_places, units=_strike_units)
            self._attacked_places = []
            # 绑定单位句柄的攻击指令（暴雪星际争霸等价机制）——见
            # ``_order_attack_hidden_buildings``。
            self._order_attack_hidden_buildings(_strike_units)
            return
        if goal == "defend":
            places = list(self._attacked_places or ())
            if not places:
                places = self._home_threatened_places()
            if places:
                self._eventually_attack(places)
            else:
                self._defensive_routine()
            self._attacked_places = []
            return
        if goal == "age":
            if self._attacked_places:
                self._eventually_attack(self._attacked_places)
                self._attacked_places = []
            else:
                self._defensive_routine()
            return
        if goal == "scout":
            self._defensive_routine()
            self._attacked_places = []
            return
        if self._attacked_places:
            self._eventually_attack(self._attacked_places)
            self._attacked_places = []
        elif self.constant_attacks:
            self._eventually_attack(self._enemy_presence)
        else:
            self._defensive_routine()

    def _follow_plan_guarded(self):
        try:
            self._follow_plan()
        except RuntimeError:
            warning(
                "recursion error with %s; current ai.txt line is: %s",
                self.AI_type,
                self._plan[self._line_nb],
            )
            if IS_DEV_VERSION:
                exception("")
            self._line_nb += 1

    # ------------------------------------------------------------------
    # Attribute-driven type discovery (no faction type-name literals).
    # ai.txt still uses semantic names via equivalent(); economy/naval/
    # housing code must work for arbitrary mods from rules attributes.
    # ------------------------------------------------------------------

    def _discovery_cache_get(self, key, factory):
        turn = getattr(getattr(self, "world", None), "turn", -1)
        cache = getattr(self, "_type_discovery_cache", None)
        if cache is None or cache.get("_turn") != turn:
            cache = {"_turn": turn}
            self._type_discovery_cache = cache
        if key not in cache:
            cache[key] = factory()
        return cache[key]

    def _play_memo_get(self, key, factory):
        """Cache a value for the rest of this Computer.play() turn only."""
        memo = getattr(self, "_play_memo", None)
        if memo is None:
            return factory()
        if key not in memo:
            memo[key] = factory()
        return memo[key]

    def _iter_ground_worker_classes(self):
        """Worker classes for the land economy (ground or flying; not boats)."""
        for name in rules.classnames():
            uc = rules.unit_class(name)
            if uc is None:
                continue
            try:
                if not issubclass(uc, Worker):
                    continue
            except TypeError:
                continue
            if getattr(uc, "airground_type", "ground") == "water":
                continue
            yield name, uc

    def _faction_peasant_type_name(self):
        """This race's villager from the faction table, or None."""
        faction = getattr(self, "faction", None)
        if not faction:
            return None
        eq = getattr(self, "equivalent", None)
        if not callable(eq):
            return None
        try:
            name = eq("peasant")
        except Exception:
            return None
        if name and rules.unit_class(name) is not None:
            return name
        return None

    def _worker_buildable_type_names(self):
        def _compute():
            names = set()
            seen_types = set()
            for w in getattr(self, "_workers", ()) or ():
                tn = getattr(w, "type_name", None)
                if tn in seen_types:
                    continue
                if tn is not None:
                    seen_types.add(tn)
                built = getattr(w, "can_build", ()) or ()
                if built:
                    names.update(built)
                    continue
                # A live worker whose instance exposes no can_build (stubs,
                # or a Creature whose property resolves to nothing) still has
                # its rules-level build list.  Fall back to the rules class so
                # the AI knows what its villagers can erect.
                if tn:
                    uc = rules.unit_class(tn)
                    if uc is not None:
                        built = rules.class_rules_attr(uc, "can_build", ()) or ()
                        if built:
                            names.update(built)
            # Living workers with empty can_build (CrazyMod ouvriere_marcheuse
            # places buildings via hatchery skills) must not fall through to
            # every race's villager. That made zerg AI get mairie / travailleur.
            if seen_types:
                return frozenset(names)
            peasant = self._faction_peasant_type_name()
            if peasant:
                uc = rules.unit_class(peasant)
                if uc is not None:
                    names.update(rules.class_rules_attr(uc, "can_build", ()) or ())
                return frozenset(names)
            # No faction (vanilla): historic scan of every land villager.
            for _name, uc in self._iter_ground_worker_classes():
                built = rules.class_rules_attr(uc, "can_build", ()) or ()
                if built:
                    names.update(built)
            return frozenset(names)

        return self._play_memo_get(
            "worker_buildables_play",
            lambda: self._discovery_cache_get("worker_buildables", _compute),
        )

    def _primary_worker_type_name(self):
        def _compute():
            counts = {}
            for u in getattr(self, "_workers", ()) or ():
                tn = getattr(u, "type_name", None)
                if tn:
                    counts[tn] = counts.get(tn, 0) + 1
            if counts:
                return max(counts, key=counts.get)
            peasant = self._faction_peasant_type_name()
            if peasant:
                return peasant
            owned = set()
            for u in getattr(self, "units", ()) or ():
                tn = getattr(u, "type_name", None)
                if tn:
                    owned.add(tn)
            best = None
            best_score = -1
            for name, uc in self._iter_ground_worker_classes():
                score = 0
                if rules.class_rules_attr(uc, "can_build", ()):
                    score += 2
                if rules.class_rules_attr(uc, "can_gather_deposit", ()) or rules.class_rules_attr(
                    uc, "can_gather_building", ()
                ):
                    score += 1
                makers = rules.get_makers(name) or ()
                if owned.intersection(makers):
                    score += 10
                if score > best_score:
                    best_score = score
                    best = name
            return best

        return self._discovery_cache_get("primary_worker", _compute)

    def _main_base_type_names(self):
        """Buildings that train the primary worker (townhall / nexus / cc…)."""

        def _compute():
            worker = self._primary_worker_type_name()
            if not worker:
                return ()
            makers = rules.get_makers(worker) or ()
            return tuple(m for m in makers if rules.unit_class(m) is not None)

        return self._discovery_cache_get("main_base_types", _compute)

    def _housing_type_names(self):
        """Supply buildings: provide population and are not the main base.

        Prefer real houses (high population_provided, meadow build) over castles
        or exit-only walls/gates that also happen to grant a little pop.
        """

        def _compute():
            main = set(self._main_base_type_names())
            ranked = []
            for name in self._worker_buildable_type_names():
                if name in main:
                    continue
                uc = rules.unit_class(name)
                if uc is None:
                    continue
                pop = int(getattr(uc, "population_provided", 0) or 0)
                if pop <= 0:
                    continue
                # Walls/gates are not housing — building them for supply spams
                # cannot_build_here on exits.
                if getattr(uc, "is_buildable_on_exits_only", 0):
                    continue
                if getattr(uc, "is_a_gate", 0):
                    continue
                cost = sum(getattr(uc, "cost", ()) or ())
                ranked.append((name, pop, cost))
            # More pop first, then cheaper, then stable name order.
            ranked.sort(key=lambda item: (-item[1], item[2], item[0]))
            return tuple(item[0] for item in ranked)

        return self._discovery_cache_get("housing_types", _compute)

    def _storage_building_type_names(self, resource_index):
        resource_type = f"resource{resource_index + 1}"

        def _compute():
            result = []
            for name in self._worker_buildable_type_names():
                uc = rules.unit_class(name)
                if uc is None:
                    continue
                stores = getattr(uc, "storable_resource_types", ()) or ()
                if resource_type in stores:
                    result.append(name)
            return tuple(result)

        return self._discovery_cache_get(
            f"storage_{resource_index}", _compute
        )

    def _gate_type_names(self):
        def _compute():
            result = []
            for name in self._worker_buildable_type_names():
                uc = rules.unit_class(name)
                if uc is not None and getattr(uc, "is_a_gate", 0):
                    result.append(name)
            return tuple(result)

        return self._discovery_cache_get("gate_types", _compute)

    def _naval_yard_type_names(self):
        def _compute():
            result = []
            for name in self._worker_buildable_type_names():
                uc = rules.unit_class(name)
                if uc is None:
                    continue
                if getattr(uc, "is_buildable_near_water_only", False):
                    result.append(name)
                    continue
                for t in rules.class_can_train(uc) or ():
                    tc = rules.unit_class(t)
                    if tc is not None and getattr(tc, "airground_type", None) == "water":
                        result.append(name)
                        break
            return tuple(result)

        return self._discovery_cache_get("naval_yards", _compute)

    def _trainable_from_types(self, maker_names):
        result = []
        seen = set()
        for maker in maker_names or ():
            uc = rules.unit_class(maker)
            if uc is None:
                continue
            for t in rules.class_can_train(uc) or ():
                if t not in seen:
                    seen.add(t)
                    result.append(t)
        return result

    def _token_is_army_for_inject(self, name):
        if self._is_worker_type_name(name):
            return False
        uc = rules.unit_class(name)
        if uc is None or getattr(uc, "is_a_building", False):
            return False
        if getattr(uc, "transport_capacity", 0):
            return False
        return True

    def _owned_trainable_type_names(self):
        """Trainable types from currently owned, operable buildings."""
        seen = set()
        names = []
        units = getattr(self, "units", ()) or ()
        for u in sorted(units, key=lambda x: getattr(x, "id", 0)):
            if not getattr(u, "is_a_building", False):
                continue
            if getattr(u, "place", None) is None:
                continue
            if not building_can_operate(u):
                continue
            for t in effective_can_train(u) or ():
                mapped = self.equivalent(t) if callable(getattr(self, "equivalent", None)) else t
                if mapped in seen or not self._token_is_army_for_inject(mapped):
                    continue
                seen.add(mapped)
                names.append(mapped)
        return tuple(names)

    def _water_transport_type_names(self):
        def _compute():
            candidates = self._trainable_from_types(self._naval_yard_type_names())
            if not candidates:
                candidates = [
                    n
                    for n in rules.classnames()
                    if (uc := rules.unit_class(n)) is not None
                    and getattr(uc, "airground_type", None) == "water"
                    and getattr(uc, "transport_capacity", 0) > 0
                ]
            result = []
            for name in candidates:
                uc = rules.unit_class(name)
                if uc is None:
                    continue
                if getattr(uc, "airground_type", None) != "water":
                    continue
                if getattr(uc, "transport_capacity", 0) <= 0:
                    continue
                result.append(name)
            return tuple(result)

        return self._discovery_cache_get("water_transports", _compute)

    def _air_transport_type_names(self):
        """Trainable air units with transport_capacity (new_flyingmachine, dropships)."""

        def _compute():
            candidates = self._trainable_from_types(self._worker_buildable_type_names())
            if not candidates:
                candidates = list(rules.classnames())
            result = []
            for name in candidates:
                uc = rules.unit_class(name)
                if uc is None:
                    continue
                if getattr(uc, "airground_type", None) != "air":
                    continue
                if getattr(uc, "transport_capacity", 0) <= 0:
                    continue
                result.append(name)
            result.sort(
                key=lambda n: sum(getattr(rules.unit_class(n), "cost", ()) or ())
            )
            return tuple(result)

        return self._discovery_cache_get("air_transports", _compute)

    def _has_air_transport_trainer(self):
        for name in self._air_transport_type_names():
            for maker in rules.get_makers(name) or ():
                if self.nb(maker) or self.future_nb(maker):
                    return True
        return False

    def _water_warship_type_names(self):
        def _compute():
            candidates = self._trainable_from_types(self._naval_yard_type_names())
            if not candidates:
                candidates = list(rules.classnames())
            result = []
            for name in candidates:
                uc = rules.unit_class(name)
                if uc is None:
                    continue
                if getattr(uc, "airground_type", None) != "water":
                    continue
                if getattr(uc, "transport_capacity", 0) > 0:
                    continue
                if not (getattr(uc, "mdg", 0) or getattr(uc, "rdg", 0)):
                    continue
                result.append(name)
            # Prefer cheaper warships first (destroyer before battleship).
            result.sort(
                key=lambda n: sum(getattr(rules.unit_class(n), "cost", ()) or ())
            )
            return tuple(result)

        return self._discovery_cache_get("water_warships", _compute)

    def _water_worker_type_names(self):
        """Trainable water workers (fishing ships): gather deposit/building, no warship."""

        def _compute():
            candidates = self._trainable_from_types(self._naval_yard_type_names())
            if not candidates:
                candidates = list(rules.classnames())
            result = []
            for name in candidates:
                uc = rules.unit_class(name)
                if uc is None:
                    continue
                if getattr(uc, "airground_type", None) != "water":
                    continue
                if getattr(uc, "transport_capacity", 0) > 0:
                    continue
                if getattr(uc, "mdg", 0) or getattr(uc, "rdg", 0):
                    continue
                if not (
                    getattr(uc, "can_gather_deposit", None)
                    or getattr(uc, "can_gather_building", None)
                ):
                    continue
                result.append(name)
            result.sort(
                key=lambda n: sum(getattr(rules.unit_class(n), "cost", ()) or ())
            )
            return tuple(result)

        return self._discovery_cache_get("water_workers", _compute)

    def _preferred_warehouse_class(self, resource_type=None):
        """Pick a buildable warehouse class; prefer dedicated storage when possible."""
        candidates = []
        for name in self._worker_buildable_type_names():
            uc = rules.unit_class(name)
            if uc is None:
                continue
            stores = tuple(getattr(uc, "storable_resource_types", ()) or ())
            if not stores:
                continue
            if resource_type is not None and resource_type not in stores:
                continue
            dedicated = 1 if len(stores) == 1 else 0
            coverage = len(stores)
            cost = sum(getattr(uc, "cost", ()) or ())
            # Dedicated dropoff near wood > multi-purpose hall when resource given;
            # otherwise prefer widest coverage (main hall).
            if resource_type is not None:
                score = (dedicated, -cost, coverage)
            else:
                score = (coverage, dedicated, -cost)
            candidates.append((score, name, uc))
        if not candidates:
            return None
        candidates.sort(key=lambda x: x[0], reverse=True)
        return candidates[0][2]

    def _best_warehouse(self, place=None, resource_type=None):
        if resource_type is None and isinstance(place, Deposit):
            resource_type = getattr(place, "resource_type", None)
        return self._preferred_warehouse_class(resource_type=resource_type)

    def _warehouse_economy_enabled(self):
        wh = self._preferred_warehouse_class()
        return wh is not None and bool(getattr(wh, "storable_resource_types", None))

    def _has_dedicated_dropoff_types(self):
        """True if workers can build a single-resource drop-off that is not the main base."""

        def _compute():
            main = set(self._main_base_type_names())
            for name in self._worker_buildable_type_names():
                if name in main:
                    continue
                uc = rules.unit_class(name)
                if uc is None:
                    continue
                stores = tuple(getattr(uc, "storable_resource_types", ()) or ())
                if len(stores) == 1:
                    return True
            return False

        return self._discovery_cache_get("dedicated_dropoff", _compute)

    def _auto_warehouse_expansion_enabled(self):
        """Build extra drop-offs when a dedicated mill/lumber/mining type exists.

        The generic warehouse lookup prefers the main hall (widest coverage).
        That must not disable lumber mills just because the town center already
        stores wood.
        """
        if self._has_dedicated_dropoff_types():
            return True
        wh_type = self._preferred_warehouse_class()
        if wh_type is None:
            return False
        main = self._main_base_type_names()
        if wh_type.type_name in main and self.nb(list(main)) >= 1:
            return False
        return True

    def _is_owned_farm(self, building):
        """True if this building is a food *producer* the AI owns.

        The predicate is data-driven so it must not confuse a food *store*
        (the AoE2 mill / town center, the Mongol pasture) with a food
        *producer* (the farm):

        * a producer has ``auto_cultivate`` — it makes its own food and has
          to be replanted;
        * a store has ``storable_resource_types`` — villagers deposit food
          there, it never grows anything.

        A building that satisfies *both* would be ambiguous, so the store
        wins: the drop-off must never be mistaken for a food source.
        """
        if building is None:
            return False
        if not getattr(building, "is_a_building", False):
            return False
        owner = getattr(building, "player", None)
        player = getattr(self, "player", None)
        if owner is not None and player is not None and owner is not player:
            return False
        stores = tuple(getattr(building, "storable_resource_types", ()) or ())
        if "resource3" in stores:
            # A drop-off, not a producer.
            return False
        if getattr(building, "auto_cultivate", 0):
            return True
        return getattr(building, "production_type", None) == "resource3"

    def _is_food_provider_building(self, building_type):
        """True for the buildings that make the AI's renewable food source.

        AoE2: the *mill* (100 wood) is the prerequisite of the *farm* (60
        wood).  The mill is not a food producer itself (its production_type is
        resource1/wood) but it is what unlocks the farm, so it must be treated
        as part of the food plan.
        """
        if building_type is None:
            return False
        name = getattr(building_type, "type_name", None) or getattr(
            building_type, "__name__", None
        )
        if name == "farm":
            return True
        if name == "mill":
            return True
        parents = set(getattr(building_type, "expanded_is_a", ()) or ())
        parents.update(getattr(building_type, "is_a", ()) or ())
        if "mill" in parents:
            return True
        if getattr(building_type, "auto_cultivate", 0):
            return True
        return getattr(building_type, "production_type", None) == "resource3"

    def _food_provider_chain_wood(self):
        """Wood needed to get the food engine running from scratch.

        AoE2 farm = 60 wood, but the farm requires a mill (100 wood) that the
        AI must build first.  Without counting the mill the AI reserved only
        60 wood, spent it on something else, and never got a farm at all
        (jl3: every AI ended the game with 0 farms).
        """
        need = 0
        has_mill = False
        for u in getattr(self, "units", ()) or ():
            name = getattr(u, "type_name", None)
            if name == "mill" or name == "frank_mill" or name == "briton_mill":
                has_mill = True
                break
        if not has_mill:
            for mill_name in self._worker_buildable_type_names():
                mill = rules.unit_class(mill_name)
                if mill is None:
                    continue
                parents = set(getattr(mill, "expanded_is_a", ()) or ())
                parents.update(getattr(mill, "is_a", ()) or ())
                if mill_name != "mill" and "mill" not in parents:
                    continue
                cost = getattr(mill, "cost", None) or ()
                wood = cost[1] if len(cost) > 1 else 0
                if wood > need:
                    need = wood
                break
        return need

    def _warehouse_spend_blocked_by_wood_reserve(
        self, warehouse_cost, stores=None, building_type=None
    ):
        """True if this drop-off would steal wood needed for a get-line building."""
        cost = warehouse_cost or ()
        wood_cost = cost[1] if len(cost) > 1 else 0
        if wood_cost <= 0:
            return False
        # The mill is the prerequisite of the farm.  Blocking it because the
        # wood reserve exists to *protect the food plan* is a deadlock: the
        # AI banks wood for a farm it can never build because the building
        # that enables the farm is refused first (jl3: 0 farms for every AI,
        # food stalled at ~335 and the 500-food feudal click never came).
        if self._is_food_provider_building(building_type):
            return False
        stores = tuple(stores or ())
        later = self._later_age_startable_production_wood()
        res = getattr(self, "resources", None) or ()
        wood = res[1] if len(res) > 1 else 0
        # Blacksmith (etc.) for any_buildings must beat mills/camps; the lumber
        # "income investment" exception below must not spend that unlock stash.
        unlock_w = self._next_plan_phase_building_wood_need()
        if unlock_w and wood - wood_cost < unlock_w:
            return True
        # After castle, a gold/stone camp must not spend the workshop stash
        # even if the get-line wood reserve is briefly unseen on a watchdog line.
        if (
            stores
            and "resource2" not in stores
            and (
                self._wood_below_pending_building()
                or (later and wood < later)
                or (later and wood - wood_cost < later)
            )
        ):
            return True
        reserve = self._plan_expensive_wood_reserve(ignore_age_defer=True)
        if not reserve:
            return False
        if wood >= reserve:
            return True
        if wood - wood_cost >= reserve:
            return False
        if not self._owns_get_line_production_building():
            return True
        # After barracks: a lumber drop-off is an income investment unless we
        # are already close enough to place the next production building.
        # Callers that only pass a cost are treated as lumber (legacy tests).
        if not stores or "resource2" in stores:
            return wood * 5 >= reserve * 4
        # Gold/stone camps are not wood income; wait for the stash.
        return True

    def _dedicated_dropoff_at_cap(self, wh_type):
        """True if we already have enough copies of this single-resource drop-off."""
        if wh_type is None:
            return True
        stores = tuple(getattr(wh_type, "storable_resource_types", ()) or ())
        if len(stores) != 1:
            return False
        name = getattr(wh_type, "type_name", None)
        if not name:
            return False
        reserve = self._plan_expensive_wood_reserve(ignore_age_defer=True)
        cap = 1 if reserve else 2
        return self.future_nb(name) >= cap

    def _issue_build(self, type_name, target, workers=None):
        cls = rules.unit_class(type_name)
        worker_name = self._primary_worker_type_name()
        maker_cls = rules.unit_class(worker_name) if worker_name else None
        if cls is None or maker_cls is None:
            return False
        if workers is None:
            workers = self._workers
        target_id = target.id if hasattr(target, "id") else target
        limit = build_worker_count(maker_cls, cls)
        issued = 0
        for w in workers:
            if issued >= limit:
                break
            if worker_can_build(w, type_name):
                w.take_order(["build", type_name, target_id])
                self._invalidate_play_derived_counts()
                issued += 1
        return issued > 0

    def _square_has_finished_dropoff(self, place, resource_type):
        """True if this square already has a completed building that stores the resource."""
        if place is None or resource_type is None:
            return False
        for o in getattr(place, "objects", ()) or ():
            if isinstance(o, BuildingSite):
                continue
            stores = getattr(o, "storable_resource_types", None)
            if stores and resource_type in stores:
                return True
        return False

    def _dropoff_building_site_on_square(self, place, resource_type):
        """BuildingSite on this square whose type would store the resource."""
        if place is None or resource_type is None:
            return None
        for o in getattr(place, "objects", ()) or ():
            if not isinstance(o, BuildingSite):
                continue
            stores = getattr(getattr(o, "type", None), "storable_resource_types", None)
            if stores and resource_type in stores:
                return o
        return None

    def _adjacent_usable_dropoff(self, place, resource_type):
        """Finished drop-off or warehouse site on an orthogonally adjacent square.

        Expansion only cares whether path distance exceeds one square_width.
        Neighbor squares are the only ones that can be that close, so this
        replaces nearest_warehouse + A*.
        """
        if place is None or resource_type is None:
            return None
        for e in getattr(place, "exits", ()) or ():
            other = getattr(e, "other_side", None)
            dest = getattr(other, "place", None) if other is not None else None
            if dest is None:
                continue
            try:
                if e.is_blocked(self, ignore_enemy_walls=True):
                    continue
            except Exception:
                continue
            try:
                if other.is_blocked(self, ignore_enemy_walls=True):
                    continue
            except Exception:
                continue
            try:
                if self.square_is_dangerous(dest):
                    continue
            except Exception:
                pass
            if self._square_has_finished_dropoff(dest, resource_type):
                return ("finished", None)
            site = self._dropoff_building_site_on_square(dest, resource_type)
            if site is not None:
                return ("site", site)
        return None

    def _warehouse_is_too_far(self, place, wh):
        """True if the drop-off is farther than one square (or has no safe path).

        Path length is at least Euclidean distance, so a warehouse more than
        one square_width away cannot satisfy the old ``d > square_width``
        test — skip A*. Orthogonal neighbors still need the avoid=True path.
        """
        if wh is None:
            return True
        wh_place = getattr(wh, "place", None)
        if wh_place is None:
            return True
        if wh_place is place:
            return False
        try:
            dx = place.x - wh_place.x
            dy = place.y - wh_place.y
            sw = self.world.square_width
            if dx * dx + dy * dy > sw * sw:
                return True
            d = place.shortest_path_distance_to(wh_place, self, avoid=True)
            return d > sw
        except Exception:
            return True

    def _build_a_warehouse_for(self, deposit):
        place = getattr(deposit, "place", None)
        if place is None:
            return
        resource_type = getattr(deposit, "resource_type", None)

        nearby_workers = [
            v
            for v in self._workers
            if (
                v.place is place
                or v.orders
                and v.orders[0].keyword == "gather"
                and (
                    v.orders[0].target is None
                    or v.orders[0].target.place is place
                )
            )
        ]
        if not nearby_workers:
            return

        # Home gold/wood sits on the townhall square: no A* needed.
        if self._square_has_finished_dropoff(place, resource_type):
            return

        site = self._dropoff_building_site_on_square(place, resource_type)
        if site is not None:
            if getattr(site, "_self_construct", False):
                return
            for v in nearby_workers:
                if worker_can_repair(v):
                    v.take_order(["repair", site.id])
                    return
            return

        adj = self._adjacent_usable_dropoff(place, resource_type)
        if adj is not None:
            kind, adj_site = adj
            if kind == "finished":
                return
            if adj_site is not None:
                if getattr(adj_site, "_self_construct", False):
                    return
                for v in nearby_workers:
                    if worker_can_repair(v):
                        v.take_order(["repair", adj_site.id])
                        return
                return

        # No drop-off within one square: equivalent to path d > square_width.
        wh_type = self._best_warehouse(resource_type=getattr(deposit, "resource_type", None))
        if wh_type is None:
            return
        # Never place a second town center / command center as a "drop-off".
        if getattr(wh_type, "type_name", None) in set(self._main_base_type_names()):
            return
        if self._dedicated_dropoff_at_cap(wh_type):
            return
        meadow = choose_build_target(
            self, wh_type, starting_place=deposit.place
        ) or self.choose(
            getattr(self.world, "building_land", "meadow"),
            starting_place=deposit.place,
        )
        if meadow:
            from .worldrequirements import requirements_satisfied

            if not requirements_satisfied(
                self, getattr(wh_type, "requirements", ()) or ()
            ):
                return
            cost = getattr(wh_type, "cost", None) or ()
            if self.missing_resources(cost):
                return
            stores = tuple(
                getattr(wh_type, "storable_resource_types", ()) or ()
            )
            if self._warehouse_spend_blocked_by_wood_reserve(
                cost, stores=stores
            ):
                return
            self._issue_build(wh_type.type_name, meadow, nearby_workers)

    def _maintain_expansions(self):
        """Build extra main bases.

        Two sources of the target count:

        * ``ai.txt`` says ``expand N`` -- the AI then wants N bases in
          total (the starting one counts).
        * otherwise the AI decides for itself, from the population
          pressure and the base's own rules attributes.

        The automatic part is deliberately conservative: a base is only
        opened when the housing is nearly full, the cost is affordable,
        and there is still room to build one.  Every one of those checks
        is rules-driven, so a mod without a population limit, without a
        buildable base, or with a base that says it is not worth
        expanding, simply never expands.
        """
        bases = self._main_base_type_names()
        if not bases:
            return
        townhall = bases[0]
        cls = rules.unit_class(townhall)
        if cls is None:
            return
        target = self._target_townhalls
        if target <= 0:
            target = self._automatic_base_target()
            if target <= 0:
                return
        if self.future_nb(list(bases)) >= target:
            return
        if self.missing_resources(cls.cost):
            return
        if not _ai_economy.base_is_worth_expanding(rules, townhall):
            return
        # Do not spend the wood the plan is saving for its next building:
        # a base that costs the barracks wood is a base the plan never
        # gets to.
        if self._plan_expensive_wood_reserve(ignore_age_defer=True):
            return
        self.build_or_train_or_upgradeto_or_summon(townhall)

    def _automatic_base_target(self):
        """How many bases the AI wants, when it decides by itself.

        ``0`` means "do not expand on its own".  The rules that decide:

        * the difficulty (a beginner AI never expands by itself);
        * the population pressure (the AI's own housing must be nearly
          full -- *not* the world's global population limit, which is
          shared by every player and is far too large to ever be
          reached);
        * the base's own ``ai_base_worth_expanding`` attribute.
        """
        budget = _ai_economy.expansion_headroom(getattr(self, "AI_type", None))
        if budget <= 0:
            return 0
        bases = self._main_base_type_names()
        if not bases:
            return 0
        if not _ai_economy.base_is_worth_expanding(rules, bases[0]):
            return 0
        # ``self.population`` is the housing the AI's own buildings
        # provide; ``self.used_population`` is what its units consume.
        try:
            capacity = int(self.population)
            used = int(self.used_population)
        except (TypeError, ValueError):
            return 0
        if not _ai_economy.population_is_pressured(capacity, used):
            return 0
        # The starting base counts toward the total, so a budget of 1
        # means "one base in addition to the one the AI starts with".
        owned = self.future_nb(list(bases))
        return owned + budget

    def _build_a_warehouse_if_useful(self):
        if not self._warehouse_economy_enabled() or not self._auto_warehouse_expansion_enabled():
            return
        seen = set()
        for u in self._workers:
            for o in u.orders:
                if o.keyword != "gather":
                    continue
                target = o.target
                if target is None or target.place is None:
                    continue
                tid = getattr(target, "id", None)
                if tid is None:
                    tid = id(target)
                if tid in seen:
                    continue
                seen.add(tid)
                self._build_a_warehouse_for(target)

    def _iter_types_on_get_line(self, line):
        """Yield unit type names named on one ai.txt ``get`` line."""
        yield from self._types_on_get_line(line)

    def _types_on_get_line(self, line):
        if not isinstance(line, str) or not line.startswith("get "):
            return ()
        return self._play_memo_get(
            ("get_line_types", line),
            lambda: self._types_on_get_line_compute(line),
        )

    def _types_on_get_line_compute(self, line):
        names = []
        for token in line.split()[1:]:
            if re.match("^[0-9]+$", token):
                continue
            name = self.equivalent(token)
            if rules.unit_class(name) is not None:
                names.append(name)
        return tuple(names)

    def _iter_current_get_line_types(self):
        """Yield unit type names named on the current ai.txt ``get`` line."""
        yield from self._current_get_line_types()

    def _current_get_line_types(self):
        return self._play_memo_get(
            ("cur_get_types", getattr(self, "_line_nb", 0)),
            self._current_get_line_types_compute,
        )

    def _current_get_line_types_compute(self):
        plan = getattr(self, "_plan", None) or []
        try:
            line = plan[self._line_nb]
        except Exception:
            return ()
        return self._types_on_get_line(line)

    def _iter_lookahead_get_line_types(self, extra_gets=2):
        """Yield types on the current get line and the next few get lines.

        Intermediate waves put castle/siege units on later ``get`` lines.
        Looking ahead lets the AI click castle and save food while still
        finishing the feudal barracks/archery wave.
        """
        yield from self._lookahead_get_line_types(extra_gets)

    def _lookahead_get_line_types(self, extra_gets=2):
        return self._play_memo_get(
            ("look_get_types", int(extra_gets), getattr(self, "_line_nb", 0)),
            lambda: self._lookahead_get_line_types_compute(extra_gets),
        )

    def _lookahead_get_line_types_compute(self, extra_gets=2):
        plan = getattr(self, "_plan", None) or []
        try:
            start = int(self._line_nb or 0)
        except Exception:
            start = 0
        names = []
        yielded_gets = 0
        i = start
        n = len(plan)
        while i < n and yielded_gets <= extra_gets:
            line = plan[i]
            if isinstance(line, str) and line.startswith("get "):
                names.extend(self._types_on_get_line(line))
                yielded_gets += 1
            i += 1
        return tuple(names)

    def _phase_requirement_names(self, type_name):
        """``class phase`` names listed in this type's ``has`` requirements."""
        cache = getattr(self, "_phase_req_cache", None)
        if cache is None:
            cache = {}
            self._phase_req_cache = cache
        if type_name not in cache:
            from .worldrequirements import parse_requirement_clauses

            found = []
            t = rules.unit_class(type_name)
            if t is not None:
                for clause in parse_requirement_clauses(
                    getattr(t, "requirements", ()) or ()
                ):
                    if clause[0] != "has":
                        continue
                    r = clause[1]
                    if rules.get(r, "class") == ["phase"] and r not in found:
                        found.append(r)
            cache[type_name] = tuple(found)
        return cache[type_name]

    def _upgrade_name_set(self):
        return self._play_memo_get(
            ("upgrade_set",),
            lambda: frozenset(getattr(self, "upgrades", None) or ()),
        )

    def _unmet_phase_names_for_type(self, type_name, include_makers=True):
        """Unmet ``class phase`` requirements of a unit (and optionally its makers)."""
        return self._play_memo_get(
            ("unmet_phases_type", type_name, bool(include_makers)),
            lambda: self._unmet_phase_names_for_type_compute(
                type_name, include_makers
            ),
        )

    def _unmet_phase_names_for_type_compute(self, type_name, include_makers=True):
        """Unmet ``class phase`` requirements of a unit (and optionally its makers)."""
        upg = self._upgrade_name_set()
        found = []

        def _add_from(tn):
            for r in self._phase_requirement_names(tn):
                if r not in upg and r not in found:
                    found.append(r)

        _add_from(type_name)
        if not include_makers:
            return found
        for maker in rules.get_makers(type_name) or ():
            mc = rules.unit_class(maker)
            if mc is None:
                continue
            try:
                if issubclass(mc, Worker):
                    continue
            except TypeError:
                continue
            _add_from(maker)
        return found

    def _plan_unmet_phase_names(self, lookahead=False):
        """Phases still needed by the current get line (and later waves if asked)."""
        return self._play_memo_get(
            ("unmet_phases", bool(lookahead), getattr(self, "_line_nb", 0)),
            lambda: self._plan_unmet_phase_names_compute(lookahead),
        )

    def _plan_unmet_phase_names_compute(self, lookahead=False):
        order = ("dark_age", "feudal_age", "castle_age", "imperial_age")
        found = []
        names = (
            self._iter_lookahead_get_line_types()
            if lookahead
            else self._iter_current_get_line_types()
        )
        for name in names:
            for phase in self._unmet_phase_names_for_type(name):
                if phase not in found:
                    found.append(phase)
        found.sort(key=lambda p: order.index(p) if p in order else 99)
        return found

    def _plan_has_deferred_unit_phase(self):
        """True if a current-line unit itself still needs an age (not just its building)."""
        for name in self._iter_current_get_line_types():
            if self._is_worker_type_name(name):
                continue
            if self._unmet_phase_names_for_type(name, include_makers=False):
                return True
        return False

    def _should_click_plan_phase(self):
        """Click the earliest unmet age for the current/next get waves."""
        return self._play_memo_get(
            ("click_phase", getattr(self, "_line_nb", 0)),
            self._should_click_plan_phase_compute,
        )

    def _should_click_plan_phase_compute(self):
        # Click an age the current get line itself still needs.
        if self._plan_unmet_phase_names(lookahead=False):
            return True
        # Dark villager wave: feudal is only on later lines — still click it.
        if self._before_first_expensive_food_age():
            return bool(self._plan_unmet_phase_names(lookahead=True))
        # Do not skip a feudal army to rush castle from a later get line.
        return False

    def _click_plan_phase_if_ready(self):
        """Bank age cost and get() the next plan phase (buildings + advance)."""
        phases = self._plan_unmet_phase_names(lookahead=True)
        if not phases or not self._should_click_plan_phase():
            return
        pc = rules.unit_class(phases[0])
        if pc is not None:
            cost = getattr(pc, "cost", None) or ()
            pop = getattr(pc, "population_cost", 0) or 0
            if cost:
                # Even if any_buildings still blocks advance, pull villagers onto
                # food/gold so orchards are used while blacksmith is placed.
                self.gather(cost, pop)
        self.get(1, phases[0])

    def _age_up_missing_resource_types(self):
        """Resource type names still needed to click the next plan age-up."""
        return self._play_memo_get(
            ("age_missing", getattr(self, "_line_nb", 0)),
            self._age_up_missing_resource_types_compute,
        )

    def _age_up_missing_resource_types_compute(self):
        """Resource type names still needed to click the next plan age-up."""
        if not self._should_click_plan_phase():
            return frozenset()
        phases = self._plan_unmet_phase_names(lookahead=True)
        if not phases:
            return frozenset()
        pc = rules.unit_class(phases[0])
        cost = getattr(pc, "cost", None) or ()
        if not cost or getattr(self, "resources", None) is None:
            return frozenset()
        missing = self.missing_resources(cost) or ()
        return frozenset(f"resource{i + 1}" for i in missing)

    def _age_up_needs_food(self):
        # Feudal already has a mill/farm path; do not steal barracks wood.
        return self._play_memo_get("age_up_needs_food", self._age_up_needs_food_compute)

    def _age_up_needs_food_compute(self):
        if self._saving_food_for_age():
            return False
        return "resource3" in self._age_up_missing_resource_types()

    def _spend_would_block_age_up(self, cost):
        """True if this spend would leave too little for the next plan age-up.

        Dark-age loom must still fire while saving for the first expensive age.
        After that, do not dump castle food/gold into line upgrades, even on a
        watchdog get line that is not itself clicking the age this turn.
        """
        cost = cost or ()
        if self._saving_food_for_age():
            return False
        if not self._should_click_plan_phase():
            return False
        phases = self._plan_unmet_phase_names(lookahead=True)
        if not phases or not self._phase_saves_food(phases[0]):
            return False
        pc = rules.unit_class(phases[0])
        pcost = getattr(pc, "cost", None) or ()
        if not pcost:
            return False
        res = getattr(self, "resources", None) or ()
        for i, amount in enumerate(cost):
            if not amount:
                continue
            need = pcost[i] if i < len(pcost) else 0
            if not need:
                continue
            have = res[i] if i < len(res) else 0
            if have - amount < need:
                return True
        return False

    def _pending_age_up_food_cost(self):
        """Total food the next plan age-up costs (0 when there is none).

        Used by the stalled-plan fallback production: extra soldiers must
        not eat the food bank that is being saved for the age-up click
        (AoE2 jl3: the feudal click costs 500 food, one militia costs 50).

        The value is the **total** cost, not the missing part: the check
        that uses it compares ``food - unit_food_cost >= total``.  Using
        the missing part would let the AI spend the last 50 food of a
        500-food bank on a militia and then never reach the age-up at all.
        """
        if not self._should_click_plan_phase():
            return 0
        try:
            phases = self._plan_unmet_phase_names(lookahead=True)
        except Exception:
            return 0
        if not phases:
            return 0
        pc = rules.unit_class(phases[0])
        cost = getattr(pc, "cost", None) or ()
        if len(cost) <= 2:
            return 0
        return cost[2]

    def _is_worker_type_name(self, name):
        if not isinstance(name, str):
            uc = name
            try:
                return uc is not None and issubclass(uc, Worker)
            except TypeError:
                return False
        cache = self._discovery_cache_get("is_worker_name", dict)
        if name not in cache:
            uc = rules.unit_class(name)
            try:
                cache[name] = uc is not None and issubclass(uc, Worker)
            except TypeError:
                cache[name] = False
        return cache[name]

    def _phase_food_cost(self, phase_name):
        pc = rules.unit_class(phase_name) if phase_name else None
        cost = getattr(pc, "cost", None) or ()
        return cost[2] if len(cost) > 2 else 0

    def _phase_saves_food(self, phase_name):
        """True when this age-up spends a large food stockpile (AoE2 feudal)."""
        return self._phase_food_cost(phase_name) >= to_int("100")

    def _feudal_age_saves_food(self):
        """True if rules define feudal_age as an expensive-food click."""
        return self._phase_saves_food("feudal_age")

    def _saving_food_for_age(self):
        """True when the get line is blocked on the first expensive-food age-up.

        Later expensive ages (AoE2 castle is 800 food) must not freeze barracks
        or militia after an earlier expensive age is already complete.
        """
        return self._play_memo_get(
            ("saving_food", getattr(self, "_line_nb", 0)),
            self._saving_food_for_age_compute,
        )

    def _saving_food_for_age_compute(self):
        # A single lookup: the lookahead set *contains* the current get line's
        # types (see ``_lookahead_get_line_types``), so one call answers both
        # "does the current line need an age?" and "does a later wave need
        # one?".
        #
        # The AoE2 ``franks_intermediate`` plan asks for ``get 6 militia``
        # (militia is a dark-age unit) *before* the ``get 4 scout_cavalry``
        # wave that needs feudal_age.  With the current-line-only lookup the
        # AI saw no unmet phase, decided it was not saving for an age, and
        # spent every harvested food on militia (50 food each).  The food bank
        # therefore never reached the 500 food the feudal click costs, so the
        # AI never advanced past the dark age and never attacked (jl3: the
        # feudal click slipped past 24 minutes).
        #
        # So the lookahead waves decide whether the food bank is being saved
        # for an age-up -- but only while the AI has not researched *any*
        # expensive-food age yet.  A later castle wave must not freeze the
        # barracks forever, and the phase loop below already handles that:
        # an expensive-food phase that is *already researched* makes the
        # answer False.
        phases = self._plan_unmet_phase_names(lookahead=True)
        if not phases or not self._phase_saves_food(phases[0]):
            return False
        current = phases[0]
        upgrades = getattr(self, "upgrades", None) or ()
        for name in rules.classnames():
            if name == current:
                continue
            if rules.get(name, "class") != ["phase"]:
                continue
            if not self._phase_saves_food(name):
                continue
            if name in upgrades:
                return False
        return True

    def _first_expensive_food_phase_name(self):
        """Earliest high-food age in the ruleset (AoE2 feudal), or None."""
        for name in ("dark_age", "feudal_age", "castle_age", "imperial_age"):
            if rules.get(name, "class") == ["phase"] and self._phase_saves_food(name):
                return name
        return None

    def _plan_unit_type_names(self):
        """Unit type names named on any ``get`` line of the current AI plan."""
        found = []
        seen = set()
        for line in getattr(self, "_plan", None) or ():
            for name in self._iter_types_on_get_line(line):
                if name not in seen:
                    seen.add(name)
                    found.append(name)
        return found

    def _later_age_startable_production_wood(self):
        """Wood cost of an unbuilt production building unlocked after the first expensive age.

        Watchdog lines can hide workshop from the current get-line lookahead.
        Scanning every get line for a startable trainer of a planned unit keeps
        the 200-wood stash after castle even when the feudal get is active.
        """
        return self._play_memo_get(
            (
                "later_prod_wood",
                getattr(self, "_line_nb", 0),
                tuple(getattr(self, "upgrades", None) or ()),
            ),
            self._later_age_startable_production_wood_compute,
        )

    def _later_age_startable_production_wood_compute(self):
        from .worldrequirements import parse_requirement_clauses, requirements_satisfied

        first = self._first_expensive_food_phase_name()
        upgrades = getattr(self, "upgrades", None) or ()
        wanted = set(self._plan_unit_type_names())
        if not wanted:
            return 0
        best = 0
        for name in self._worker_buildable_type_names():
            uc = rules.unit_class(name)
            if uc is None:
                continue
            if self.nb(name) > 0 or self.future_nb(name) > 0:
                continue
            cost = getattr(uc, "cost", None) or ()
            wood = cost[1] if len(cost) > 1 else 0
            if wood < to_int("100"):
                continue
            reqs = getattr(uc, "requirements", ()) or ()
            if not requirements_satisfied(self, reqs):
                continue
            unlocked = False
            for clause in parse_requirement_clauses(reqs):
                if clause[0] != "has":
                    continue
                phase = clause[1]
                if (
                    rules.get(phase, "class") == ["phase"]
                    and self._phase_saves_food(phase)
                    and phase != first
                    and phase in upgrades
                ):
                    unlocked = True
                    break
            if not unlocked:
                continue
            trains = set(rules.class_rules_attr(uc, "can_train", ()) or ())
            if not (trains & wanted):
                continue
            if wood > best:
                best = wood
        return best

    def _before_first_expensive_food_age(self):
        """True until the first high-food age-up is in upgrades (AoE2 dark age)."""
        if self._saving_food_for_age():
            return True
        if not self._ruleset_has_expensive_food_age():
            return False
        return not any(
            self._phase_saves_food(name)
            for name in (getattr(self, "upgrades", None) or ())
        )

    def _watchdog_should_wait(self):
        """True if the stuck-line timer must not skip the current plan row."""
        if self._before_first_expensive_food_age():
            return True
        try:
            line = self._plan[self._line_nb]
        except Exception:
            return False
        if not isinstance(line, str) or not line.startswith("get "):
            return False

        def _ok(fn):
            try:
                return bool(fn())
            except Exception:
                return False

        if _ok(self._age_click_in_progress):
            return True
        if _ok(self._should_click_plan_phase) and _ok(
            self._age_up_missing_resource_types
        ):
            return True
        # Feudal army get intentionally does not click castle. Later-wave wood
        # (workshop) and trainer food must not freeze the stuck-line timer —
        # soldiers dying at an AFK TC would never reach the castle/ram wave.
        if (
            not self._plan_unmet_phase_names(lookahead=False)
            and self._plan_unmet_phase_names(lookahead=True)
        ):
            if self._pending_production_makers(ignore_age_defer=False):
                return True
            if _ok(self._plan_get_maker_in_progress):
                return True
            return False
        if _ok(self._wood_below_pending_building):
            return True
        if _ok(self._has_startable_plan_production_building):
            return True
        if _ok(self._plan_get_maker_in_progress):
            return True
        if _ok(self._owned_trainer_wood_need) or _ok(self._owned_trainer_food_need):
            return True
        return False

    def _ruleset_has_expensive_food_age(self):
        """True if any ``class phase`` in the loaded rules costs much food."""

        def _compute():
            for name in rules.classnames():
                if rules.get(name, "class") == ["phase"] and self._phase_saves_food(
                    name
                ):
                    return True
            return False

        return self._discovery_cache_get("expensive_food_age", _compute)

    def _no_expensive_food_age_owned(self):
        """True while the AI has not researched any expensive-food age yet.

        This is the dark-age predicate: the first expensive-food age (AoE2
        feudal, 500 food) is still ahead, so the food bank is being saved
        for it.
        """
        if not self._ruleset_has_expensive_food_age():
            return True
        return not any(
            self._phase_saves_food(name)
            for name in (getattr(self, "upgrades", None) or ())
        )

    def _first_startable_unpaid_maker_cost(self):
        """Gold, wood of the first unpaid get-line production building current ages allow.

        Does not call ``_defer_plan_get_token`` (that method must stay recursion-free).
        """
        return self._play_memo_get(
            ("first_startable", getattr(self, "_line_nb", 0)),
            self._first_startable_unpaid_maker_cost_compute,
        )

    def _first_startable_unpaid_maker_cost_compute(self):
        from .worldrequirements import requirements_satisfied

        nb = getattr(self, "nb", None)
        future_nb = getattr(self, "future_nb", None)
        if not callable(nb):
            return 0, 0
        if not callable(future_nb):
            future_nb = lambda _n: 0
        land_only = not self._map_has_water()
        for name in self._iter_plan_production_type_names():
            if self._is_worker_type_name(name):
                continue
            # Land maps never place shipyards; do not bank gold/wood for them
            # (or unit→unit “makers” like darkarcher←archer) while barracks
            # already owns the current wave.
            if land_only and self._type_needs_water(name):
                continue
            owned_maker = False
            pending = None
            for maker in rules.get_makers(name) or ():
                mc = rules.unit_class(maker)
                if mc is None:
                    continue
                try:
                    if issubclass(mc, Worker):
                        continue
                except TypeError:
                    continue
                # Morph-source makers (SC2 larva) already owned mean this
                # type is producible now; a later building maker (lair)
                # must not be treated as the pending unpaid building.
                if nb(maker) > 0 or future_nb(maker) > 0:
                    owned_maker = True
                    break
                if not getattr(mc, "is_a_building", False):
                    continue
                if land_only and self._type_needs_water(maker):
                    continue
                if nb(maker) > 0 or future_nb(maker) > 0:
                    owned_maker = True
                    break
                cost = getattr(mc, "cost", None) or ()
                gold = cost[0] if cost else 0
                wood = cost[1] if len(cost) > 1 else 0
                # Stone-only unique buildings (AoE2 castle) must not hide a later
                # wood/gold workshop on the next get line.
                if not gold and not wood:
                    continue
                if not requirements_satisfied(
                    self, getattr(mc, "requirements", ()) or ()
                ):
                    continue
                pending = mc
                break
            if owned_maker or pending is None:
                continue
            cost = getattr(pending, "cost", None) or ()
            gold = cost[0] if cost else 0
            wood = cost[1] if len(cost) > 1 else 0
            return gold, wood
        return 0, 0

    def _current_get_line_has_unpaid_production_building(self):
        """True if this get line still needs a production building placed.

        Same-line AoE2 ``archers + mangonel`` must hold archers until the
        workshop is started. Sequential CrazyMod ``earth unit`` then later
        ``fire tower`` must not hold forever — the fire tower is not on this
        line, so the plan can never start it while earth units are deferred.
        """
        nb = getattr(self, "nb", None)
        future_nb = getattr(self, "future_nb", None)
        if not callable(nb):
            return False
        if not callable(future_nb):
            future_nb = lambda _n: 0
        for name in self._iter_current_get_line_types():
            if self._is_worker_type_name(name):
                continue
            uc = rules.unit_class(name)
            if uc is not None and getattr(uc, "is_a_building", False):
                if nb(name) == 0 and future_nb(name) == 0:
                    return True
            makers = list(rules.get_makers(name) or ())
            # Any owned maker (building or morph source such as SC2 larva)
            # makes this type producible now; checking makers in list
            # order and returning on the first unpaid building (lair)
            # falsely flagged the whole line as unpaid (SC2 zerg overlord).
            producible = False
            for maker in makers:
                mc = rules.unit_class(maker)
                if mc is None:
                    continue
                try:
                    if issubclass(mc, Worker):
                        continue
                except TypeError:
                    pass
                if nb(maker) > 0 or future_nb(maker) > 0:
                    producible = True
                    break
            if producible:
                continue
            for maker in makers:
                mc = rules.unit_class(maker)
                if mc is None:
                    continue
                try:
                    if issubclass(mc, Worker):
                        continue
                except TypeError:
                    continue
                if not getattr(mc, "is_a_building", False):
                    continue
                cost = getattr(mc, "cost", None) or ()
                if any(c > 0 for c in cost):
                    return True
        return False

    def _is_pure_defense_building_type(self, type_name):
        """True when the type is a **pure** defensive building.

        A pure defensive building is a building that

        * trains no unit (``can_train`` empty),
        * researches no technology (``can_research`` empty),
        * upgrades into nothing (``can_upgrade_to`` empty), and
        * has no worker-side production role.

        crazyMod's robot build script asks for ``get 35 tour_laser`` and
        ``get 38 tour_laser`` — laser towers that cost 16 gold each and
        do nothing but shoot.  On map ``z5`` the AI spent 560 000 gold on
        35 of them while the map ran out of gold at t=1560 s with **zero**
        combat units.  That is the "resources not enough to train troops"
        failure: the money went into towers instead of an army.

        Detect this by *shape*, not by a hard-coded name list, so it works
        for any mod (AoE2's ``castle``/``tower`` are pure defense too,
        while ``barracks``/``stable`` are not).
        """
        uc = rules.unit_class(type_name)
        if uc is None:
            return False
        if not rules.class_rules_attr(uc, "is_a_building", False):
            return False
        for attr in ("can_train", "can_research", "can_upgrade_to"):
            value = rules.class_rules_attr(uc, attr, ()) or ()
            if value:
                return False
        # A building that provides a resource or storage is economic, not
        # pure defense.
        for attr in (
            "resource_volume_max",
            "storage_bonus",
            "is_an_extractor",
            "auto_production",
            "manual_production",
            "auto_cultivate",
        ):
            try:
                if rules.class_rules_attr(uc, attr, 0):
                    return False
            except Exception:
                continue
        return True

    def _defense_building_deferred_for_need(self, type_name):
        """True when a pure-defense building must wait for the army money.

        The AI's ``get`` line in crazyMod asks for laser towers *before*
        it has an army.  When the AI cannot field a meaningful strike
        force, the gold must go into soldiers instead: every gold spent
        on a tower is a soldier that does not exist, and a soldier that
        does not exist cannot kill the invisible base.

        So a pure-defense building is deferred while the AI has fewer
        combat units than the strike force it needs.  The building is
        still built later, once the army is there.
        """
        if not self._is_pure_defense_building_type(type_name):
            return False
        needed = self._hidden_strike_force_min_units
        if needed <= 0:
            return False
        # Count the combat units the AI could actually commit to a strike.
        have = 0
        for u in getattr(self, "units", ()) or ():
            if getattr(u, "is_a_building", False):
                continue
            if not isinstance(u, Soldier):
                continue
            if getattr(u, "is_inside", False):
                continue
            if getattr(u, "speed", 0) <= 0:
                continue
            if not (getattr(u, "mdg", 0) or getattr(u, "rdg", 0)):
                continue
            have += 1
        if have >= needed:
            return False
        # Only defer when there is something better to spend the gold on:
        # the AI must own a producer that can field units.
        if not self._owned_trainable_type_names():
            return False
        return True

    def _defer_plan_get_token(self, type_name, saving_for_feudal=False):
        """Skip a get-line token this turn (unmet age on the unit, or save food)."""
        return self._play_memo_get(
            (
                "defer_token",
                type_name,
                bool(saving_for_feudal),
                getattr(self, "_line_nb", 0),
            ),
            lambda: self._defer_plan_get_token_compute(
                type_name, saving_for_feudal
            ),
        )

    def _defer_plan_get_token_compute(self, type_name, saving_for_feudal=False):
        """Skip a get-line token this turn (unmet age on the unit, or save food)."""
        # Only the unit's own phase — maker buildings (barracks needs feudal in
        # default res) must still go through get() so the AI clicks the age.
        if self._unmet_phase_names_for_type(type_name, include_makers=False):
            return True
        if saving_for_feudal and not self._is_worker_type_name(type_name):
            return True
        if self._is_worker_type_name(type_name):
            n = len(getattr(self, "_workers", ()) or ())
            if n >= 6 and self._saving_food_for_age():
                phases = self._plan_unmet_phase_names()
                if phases and getattr(self, "resources", None) is not None:
                    pc = rules.unit_class(phases[0])
                    cost = getattr(pc, "cost", None) if pc is not None else None
                    if cost and self.missing_resources(cost):
                        return True
            if n >= 8:
                later = self._plan_unmet_phase_names(lookahead=False)
                if (
                    later
                    and self._phase_saves_food(later[0])
                    and getattr(self, "resources", None) is not None
                ):
                    pc = rules.unit_class(later[0])
                    cost = getattr(pc, "cost", None) if pc is not None else None
                    if cost and self.missing_resources(cost):
                        wt = rules.unit_class(type_name)
                        wcost = getattr(wt, "cost", None) or ()
                        food = wcost[2] if len(wcost) > 2 else 0
                        need = cost[2] if len(cost) > 2 else 0
                        have = 0
                        res = self.resources or ()
                        if len(res) > 2:
                            have = res[2]
                        if food and need and have - food < need:
                            return True
                trainer_food = self._owned_trainer_food_need()
                if trainer_food and getattr(self, "resources", None) is not None:
                    wt = rules.unit_class(type_name)
                    wcost = getattr(wt, "cost", None) or ()
                    food = wcost[2] if len(wcost) > 2 else 0
                    have = 0
                    res = self.resources or ()
                    if len(res) > 2:
                        have = res[2]
                    if food and have - food < trainer_food:
                        return True
            return False
        # After the age-up, do not dump wood/gold into soldiers whose own
        # production building is already up while a later startable get-line
        # building (workshop after castle) is still unpaid. Must not call
        # _iter_pending / _plan_next_production_building_cost (recursion).
        nb = getattr(self, "nb", None)
        future_nb = getattr(self, "future_nb", None)
        if callable(nb):
            uc = rules.unit_class(type_name)
            cost = getattr(uc, "cost", None) or ()
            sw = cost[1] if len(cost) > 1 else 0
            sg = cost[0] if cost else 0
            if sw or sg:
                # This hold is for soldiers. Buildings that upgrade from a
                # summoned stump (vermine termitiere ← souche) must not be
                # treated as an already-owned barracks army.
                if getattr(uc, "is_a_building", False):
                    return False
                # Supply providers (SC2 overlord: +8 pop) must never be
                # held to save for a building: at the pop cap nothing else
                # can train either, so deferring the supplier deadlocks the
                # whole economy (SC2 zerg sitting at 10/10 for 10 minutes).
                if getattr(uc, "population_provided", 0):
                    return False
                own_owned = False
                for maker in rules.get_makers(type_name) or ():
                    mc = rules.unit_class(maker)
                    try:
                        if mc is not None and issubclass(mc, Worker):
                            # Workers can "make" halls; that is not an owned
                            # barracks/range. Holding the hall itself freezes
                            # crazyMod openers (chatelet / planque / couveuse).
                            continue
                    except TypeError:
                        pass
                    # Only a building maker counts as "my production
                    # building is up". Morph sources (SC2 larva, a Soldier)
                    # listed as makers of their targets must not trigger
                    # the hold: overlord's makers are lair+larva, and
                    # counting larva as the owned producer made the AI bank
                    # for the lair forever without ever morphing (SC2 zerg
                    # on b2 capped at 10/10 with 1900 minerals unspent).
                    if mc is None or not getattr(mc, "is_a_building", False):
                        continue
                    fut = future_nb(maker) if callable(future_nb) else 0
                    if nb(maker) > 0 or fut > 0:
                        own_owned = True
                        break
                if own_owned:
                    pg, pw = self._first_startable_unpaid_maker_cost()
                    if not pg and not pw:
                        return False
                    # Same-line siege (workshop): never dump archer wood until
                    # it is placed. Later-line buildings (CrazyMod fire tower
                    # after earth units): only hold when this train would leave
                    # too little gold/wood to place them.
                    if self._current_get_line_has_unpaid_production_building():
                        if pw and sw:
                            return True
                        if pg and sg:
                            return True
                    else:
                        res = getattr(self, "resources", None) or ()
                        gold = res[0] if len(res) > 0 else 0
                        wood = res[1] if len(res) > 1 else 0
                        # A later-line building may only freeze this wave's
                        # training when it is a genuinely big spend (at
                        # least twice the soldier's cost in that resource,
                        # e.g. AoE2 workshop 200 wood vs archer 25).  When
                        # the pending building costs about the same as one
                        # soldier (WC3 altar 180 gold vs footman 135 /
                        # grunt 200), the old rule deadlocked forever: the
                        # stockpile is *always* below building+soldier, so
                        # the soldier never trains, the building is never
                        # reached (it sits on a later get line), and the
                        # army stays at zero (WC3 b2 intermediate: human /
                        # orc / night-elf barracks idle for 15 minutes with
                        # hundreds of wood banked).  Training the soldier
                        # and letting continued income pay the building
                        # next is strictly better.
                        if pw and sw and wood - sw < pw and pw >= 2 * sw:
                            return True
                        if pg and sg and gold - sg < pg and pg >= 2 * sg:
                            return True
        return False

    def _phase_advance_in_progress(self, phase_name):
        """True if a town center (or similar) is already researching this age."""
        if not phase_name:
            return False
        fut = getattr(self, "future_nb", None)
        nb = getattr(self, "nb", None)
        if not callable(fut):
            return False
        try:
            in_prod = fut(phase_name)
            have = nb(phase_name) if callable(nb) else 0
        except Exception:
            return False
        return in_prod > have

    def _age_click_in_progress(self):
        """True if the next plan age-up is already paying its research time."""
        later = self._plan_unmet_phase_names(lookahead=True)
        return bool(later) and self._phase_advance_in_progress(later[0])

    def _iter_plan_production_type_names(self):
        """Get-line unit names whose makers can still be the next wood/gold spend.

        While an expensive later age still needs food, stay on the current line
        so a later stables/workshop does not freeze farms. Once that age is
        clicking (or paid), look ahead so the 160s castle research still banks
        workshop wood.
        """
        yield from self._play_memo_get(
            ("plan_prod_types", getattr(self, "_line_nb", 0)),
            self._plan_production_type_names_compute,
        )

    def _plan_production_type_names_compute(self):
        later = self._plan_unmet_phase_names(lookahead=True)
        if (
            later
            and self._phase_saves_food(later[0])
            and not self._phase_advance_in_progress(later[0])
        ):
            # Keep farms running for that age, but still see a later-line
            # building that can already be placed (workshop after castle,
            # while imperial food is still unpaid).
            names = list(self._iter_current_get_line_types())
            names.extend(self._iter_startable_later_get_line_types())
            return tuple(names)
        return tuple(self._iter_lookahead_get_line_types(extra_gets=2))

    def _iter_startable_later_get_line_types(self):
        """Later get-line units whose maker building can already be placed.

        Two kinds of later-line units matter here:

        * units whose maker is unlocked by a *completed* post-feudal expensive
          age (stables after feudal, workshop after castle).  Their wood must
          be banked even on a watchdog line while imperial food is unpaid.
        * units whose maker has **no** age requirement at all (AoE2
          ``barracks`` only needs ``town_center``).  Those are placeable in
          dark age, so the AI must bank their 175 wood while it is still on
          the ``get 8 peasant`` line — otherwise wood stays at 35 and the
          barracks is never paid (jl3: the first AI sat on line 7 until
          9 minutes with ``wood_reserve=0``).
        """
        from .worldrequirements import parse_requirement_clauses, requirements_satisfied

        first_expensive = self._first_expensive_food_phase_name()
        upgrades = getattr(self, "upgrades", None) or ()
        seen = set()
        for name in self._iter_current_get_line_types():
            seen.add(name)
        land_only = not self._map_has_water()
        for name in self._iter_lookahead_get_line_types(extra_gets=2):
            if name in seen:
                continue
            seen.add(name)
            if self._is_worker_type_name(name):
                continue
            if land_only and self._type_needs_water(name):
                continue
            for maker in rules.get_makers(name) or ():
                mc = rules.unit_class(maker)
                if mc is None:
                    continue
                try:
                    if issubclass(mc, Worker):
                        continue
                except TypeError:
                    continue
                if not getattr(mc, "is_a_building", False):
                    continue
                if land_only and self._type_needs_water(maker):
                    continue
                if self.nb(maker) > 0 or self.future_nb(maker) > 0:
                    break
                cost = getattr(mc, "cost", None) or ()
                gold = cost[0] if cost else 0
                wood = cost[1] if len(cost) > 1 else 0
                if not gold and not wood:
                    continue
                if not requirements_satisfied(
                    self, getattr(mc, "requirements", ()) or ()
                ):
                    continue
                unlocked_by_later_age = False
                phase_requirements = []
                for clause in parse_requirement_clauses(
                    getattr(mc, "requirements", ()) or ()
                ):
                    if clause[0] != "has":
                        continue
                    phase = clause[1]
                    if rules.get(phase, "class") != ["phase"]:
                        continue
                    phase_requirements.append(phase)
                    if (
                        self._phase_saves_food(phase)
                        and phase != first_expensive
                        and phase in upgrades
                    ):
                        unlocked_by_later_age = True
                        break
                if unlocked_by_later_age:
                    yield name
                    break
                # No age requirement at all (AoE2 barracks): placeable now, so
                # its wood must be banked during the dark age.
                if not phase_requirements:
                    yield name
                    break

    def _iter_pending_production_makers(self, ignore_age_defer=False):
        """Maker classes of get-line units whose production building is not started."""
        from .worldrequirements import requirements_satisfied

        saving_for_feudal = (not ignore_age_defer) and self._saving_food_for_age()
        buildable = self._worker_buildable_type_names()
        land_only = not self._map_has_water()
        for name in self._iter_plan_production_type_names():
            if self._is_worker_type_name(name):
                continue
            if land_only and self._type_needs_water(name):
                continue
            # Full ``_defer_plan_get_token`` (soldier-hold / workshop tail) is for
            # get(); pending buildings only need own-phase + feudal-save skip.
            if saving_for_feudal:
                continue
            deferred = bool(
                self._unmet_phase_names_for_type(name, include_makers=False)
            )
            if not deferred and self.nb(name) > 0:
                continue
            owned_maker = False
            pending = []
            for maker in rules.get_makers(name) or ():
                mc = rules.unit_class(maker)
                if mc is None:
                    continue
                try:
                    if issubclass(mc, Worker):
                        continue
                except TypeError:
                    continue
                if not getattr(mc, "is_a_building", False):
                    continue
                if land_only and self._type_needs_water(maker):
                    continue
                if self.nb(maker) > 0 or self.future_nb(maker) > 0:
                    # briton_barracks counts as barracks; do not also treat
                    # frank_barracks / chinese_barracks as still-missing.
                    owned_maker = True
                    break
                # captured_barracks (cost 0) lists as a footman maker but peasants
                # cannot build it; using it as the "next" building zeroed the
                # gold/wood reserve and let farms spend the barracks stash.
                cost = getattr(mc, "cost", None) or ()
                gold = cost[0] if cost else 0
                wood = cost[1] if len(cost) > 1 else 0
                # captured_barracks (all zeros) and stone-only unique buildings
                # (AoE2 castle) must not zero the gold/wood reserve.
                if not gold and not wood:
                    continue
                if (
                    deferred
                    and not requirements_satisfied(
                        self, getattr(mc, "requirements", ()) or ()
                    )
                ):
                    if not ignore_age_defer:
                        continue
                    # ignore_age_defer banks workshop wood during the castle
                    # click. Before that click (e.g. still missing blacksmith
                    # for any_buildings 2), do not reserve 200 wood or the
                    # unlock building never gets paid.
                    if not self._age_click_in_progress():
                        continue
                pending.append(mc)
            if owned_maker:
                continue
            if not pending:
                continue
            pending.sort(
                key=lambda mc: 0
                if (
                    getattr(mc, "type_name", None) in buildable
                    or getattr(mc, "__name__", None) in buildable
                )
                else 1
            )
            for mc in pending:
                yield mc
            # First unbuilt production building only (barracks before range).
            return

    def _pending_production_makers(self, ignore_age_defer=False):
        """Tuple of pending maker classes; shared by wood/next/startable checks."""
        return self._play_memo_get(
            (
                "pending_makers",
                bool(ignore_age_defer),
                getattr(self, "_line_nb", 0),
            ),
            lambda: tuple(
                self._iter_pending_production_makers(
                    ignore_age_defer=ignore_age_defer
                )
            ),
        )

    def _plan_wood_building_cost(self, ignore_age_defer=False):
        """Wood cost of the next unbuilt production building on the get line."""
        return self._play_memo_get(
            (
                "plan_wood",
                bool(ignore_age_defer),
                getattr(self, "_line_nb", 0),
            ),
            lambda: self._plan_wood_building_cost_compute(ignore_age_defer),
        )

    def _plan_wood_building_cost_compute(self, ignore_age_defer=False):
        """Wood cost of the next unbuilt production building on the get line."""
        best = 0
        for mc in self._pending_production_makers(
            ignore_age_defer=ignore_age_defer
        ):
            cost = getattr(mc, "cost", None) or ()
            if len(cost) > 1 and cost[1] > best:
                best = cost[1]
        return best

    def _plan_next_production_building_cost(self, ignore_age_defer=False):
        """Gold, wood of the first unbuilt get-line production building."""
        return self._play_memo_get(
            (
                "plan_next",
                bool(ignore_age_defer),
                getattr(self, "_line_nb", 0),
            ),
            lambda: self._plan_next_production_building_cost_compute(
                ignore_age_defer
            ),
        )

    def _plan_next_production_building_cost_compute(self, ignore_age_defer=False):
        for mc in self._pending_production_makers(
            ignore_age_defer=ignore_age_defer
        ):
            cost = getattr(mc, "cost", None) or ()
            gold = cost[0] if cost else 0
            wood = cost[1] if len(cost) > 1 else 0
            return gold, wood
        return 0, 0

    def _would_spend_past_plan_building(self, spend_cost, ignore_age_defer=False):
        """True if this spend would leave too little gold/wood for the get-line building."""
        pg, pw = self._plan_next_production_building_cost(
            ignore_age_defer=ignore_age_defer
        )
        trainer_w = self._owned_trainer_wood_need()
        if trainer_w > pw:
            pw = trainer_w
        spend_cost = spend_cost or ()
        sg = spend_cost[0] if len(spend_cost) > 0 else 0
        sw = spend_cost[1] if len(spend_cost) > 1 else 0
        unlock_w = self._next_plan_phase_building_wood_need()
        # Exact unlock cost (blacksmith 150) must beat a larger pending maker
        # (barracks 175): castle any_buildings cannot wait on barracks wood.
        if unlock_w and sw == unlock_w:
            return False
        if unlock_w and sw < unlock_w and unlock_w > pw:
            pw = unlock_w
        if not pg and not pw:
            return False
        if (
            ignore_age_defer
            and self._age_up_needs_food()
            and not self._has_startable_plan_production_building()
            and not self._age_click_in_progress()
            and not unlock_w
        ):
            return False
        res = getattr(self, "resources", None) or ()
        gold = res[0] if len(res) > 0 else 0
        wood = res[1] if len(res) > 1 else 0
        return gold - sg < pg or wood - sw < pw

    def _plan_expensive_wood_reserve(self, ignore_age_defer=False):
        """Wood to keep for a costly production building (AoE2 175), else 0."""
        return self._play_memo_get(
            (
                "plan_expensive_wood",
                bool(ignore_age_defer),
                getattr(self, "_line_nb", 0),
            ),
            lambda: self._plan_expensive_wood_reserve_compute(ignore_age_defer),
        )

    def _plan_expensive_wood_reserve_compute(self, ignore_age_defer=False):
        cost = self._plan_wood_building_cost(ignore_age_defer=ignore_age_defer)
        later = self._later_age_startable_production_wood()
        if later > cost:
            cost = later
        trainer_w = self._owned_trainer_wood_need()
        if trainer_w > cost:
            cost = trainer_w
        unlock_w = self._next_plan_phase_building_wood_need()
        if unlock_w > cost:
            cost = unlock_w
        # Only the *production building* belongs in this reserve.
        #
        # The farm (60 wood) and the mill (100 wood) that unlocks it used to
        # be added here as well.  That was wrong in a very damaging way: the
        # dark-age reserve became 175 (barracks) + 60 (farm) + 100 (mill) +
        # 60 (replant) = 395 wood, so ``wood < reserve`` stayed true forever,
        # ``_keep_lumberjacks()`` was permanently true and every lumberjack
        # was pinned to the trees (jl3: 5-8 villagers on wood, 1-3 on food).
        # The food engine then produced ~20 food/min, the 500-food feudal
        # click never happened and the AI never attacked.
        #
        # Farm and mill wood are *demands*, not a reserve: they are paid out
        # of the wood stock as the food engine needs them (see
        # ``Computer.gather``), while the reserve only protects the wood of
        # the building the next get line is waiting for.
        #
        # The threshold used to be 100, which silently dropped the 60-wood
        # farm reserve: the reserve returned 0, the dark-age wood cap stayed
        # at 2 lumberjacks and the AI never built a farm (jl3 britons AI).
        # Any *positive* reserve must count — the reserve is a sum of
        # independent wood commitments, not a single big one.
        #
        # 100 was still far too high for the classic-RTS conversions:
        # Warcraft 3's barracks/altar cost only 50 lumber, so the reserve
        # always returned 0, ``_keep_lumberjacks()`` stayed False, the wood
        # need ratio stayed positive while gold was pinned at -2.5, and
        # every worker mined gold forever (wood frozen at 84, barracks
        # never training — the reported WC3 b2 intermediate stall).  The
        # floor is the generic low threshold (40): res cheap buildings
        # (barracks 9 wood) stay below it and keep reserve 0 as before,
        # while any real building cost (>= 50 in WC1/WC2/WC3, AoE2) counts.
        if cost >= to_int("40"):
            return cost
        return 0

    def _wood_below_pending_building(self):
        """True if wood is still short of the next get-line production building."""
        return self._play_memo_get(
            (
                "wood_below",
                getattr(self, "_line_nb", 0),
                tuple(getattr(self, "resources", None) or ()),
            ),
            self._wood_below_pending_building_compute,
        )

    def _wood_below_pending_building_compute(self):
        # Dark age must bank food for feudal; barracks wood is not the pinch yet.
        if self._before_first_expensive_food_age():
            return False
        trainer_w = self._owned_trainer_wood_need()
        _pg, pw = self._plan_next_production_building_cost(ignore_age_defer=True)
        later = self._later_age_startable_production_wood()
        if later > pw:
            pw = later
        if trainer_w > pw:
            pw = trainer_w
        if not pw:
            return False
        res = getattr(self, "resources", None) or ()
        wood = res[1] if len(res) > 1 else 0
        if wood >= pw:
            return False
        # Owned siege workshop still needs ram wood after the building is paid.
        if trainer_w and wood < trainer_w:
            return True
        # Workshop cannot be placed until castle finishes, but the 160s click
        # has already paid the food — chop then, instead of planting more farms.
        if (
            later
            or self._has_startable_plan_production_building()
            or self._age_click_in_progress()
        ):
            return True
        return False

    def _age_up_farm_wood_reserve(self):
        """Wood to keep so auto-cultivate food buildings can restart for an age-up.

        Bank one recultivate even while farms are still producing: they empty
        together, and a house or tech would otherwise spend the last 40 wood.
        """
        if self._before_first_expensive_food_age():
            return 0
        if self._wood_below_pending_building():
            return 0
        if not self._age_up_needs_food():
            return 0
        need = self._cultivate_missing_wood()
        if need:
            return need
        for u in getattr(self, "units", ()) or ():
            if not getattr(u, "auto_cultivate", 0):
                continue
            prod = getattr(u, "production_cost", None)
            if prod is None:
                prod = getattr(getattr(u, "type", None), "production_cost", None)
            prod = prod or ()
            wood = prod[1] if len(prod) > 1 else 0
            if wood:
                return wood
        return 0

    def _need_wood_for_age_up_farms(self):
        """True if a later expensive age needs food but recultivate wood is short."""
        need = self._age_up_farm_wood_reserve()
        if not need:
            return False
        res = getattr(self, "resources", None) or ()
        wood = res[1] if len(res) > 1 else 0
        return wood < need

    def _resource_is_reserved(self, resource_index):
        """True if this resource's workers must not be pulled onto another one.

        Not every resource is equally precious:

        * **food** (index 2) is reserved while the plan is banking an
          expensive age-up or a trainer needs it.  The 500-food feudal click
          is what gates the first military wave, so a farmer is never worth
          more as a lumberjack.
        * **wood** (index 1) is reserved while a production building is
          unpaid, but *only* up to the wood crew cap -- see
          ``_send_workers_toward_resources``.
        * **gold** (index 0) is never reserved here: gold is only needed for
          the get line's soldiers and for the age-up click, and a miner
          standing on an idle mine is pure waste.  jl1: the beginner AI had
          500 gold and 80 wood but its gold miner was never moved to the
          farm, so the food engine never started.
        """
        if resource_index == 2:
            return bool(
                self._age_up_needs_food() or self._saving_food_for_age()
            )
        if resource_index == 1:
            return bool(self._keep_lumberjacks())
        return False

    def _gold_is_needed(self):
        """True if the AI still has to earn gold.

        Gold is needed for the get line's soldiers (AoE2 militia 20,
        aoe_archer 45) and for the age-up click.  When the AI already has
        more gold than the plan can spend, a miner standing on an idle mine
        is pure waste and may be moved onto a farm (jl1: the beginner AI had
        500 gold, 80 wood and no food, and the gold miner was never moved).

        Without this test the gold pass and the wood pass would steal each
        other's workers every turn, so nothing was ever gathered.
        """
        gold_need = self._plan_unit_gold_need()
        if gold_need:
            res = getattr(self, "resources", None) or ()
            gold = res[0] if len(res) > 0 else 0
            if gold < gold_need:
                return True
        if "resource1" in self._age_up_missing_resource_types():
            return True
        return False

    def _keep_lumberjacks(self):
        """True when lumberjacks must not be pulled onto farms or gold.

        Dark age still banks feudal food, but ``gather(feudal)`` used to reassign
        the two wood villagers onto berries every AI turn, so a 75-wood pile
        next to the town center barely moved (jl3 barracks at 20:00).

        The *farm replant* wood counts as a wood commitment just like the
        production building: an empty farm yields nothing, so the AI needs a
        chopper until the 60 wood are there (jl3: the barracks was paid at
        4 minutes, ``_keep_lumberjacks()`` went False, every chopper was
        pulled onto the farms, the farm never got its 60 wood back and the
        food engine stayed dead -- the 500-food feudal click never came).
        """
        if self._wood_below_pending_building() or self._need_wood_for_age_up_farms():
            return True
        replant = self._cultivate_missing_wood()
        if replant:
            res = getattr(self, "resources", None) or ()
            wood = res[1] if len(res) > 1 else 0
            if wood < replant:
                return True
        reserve = self._plan_expensive_wood_reserve(ignore_age_defer=True)
        if not reserve:
            return False
        res = getattr(self, "resources", None) or ()
        wood = res[1] if len(res) > 1 else 0
        return wood < reserve

    def _wood_crew_is_needed(self):
        """True while a lumberjack is actually needed for the current wood debt.

        ``_keep_lumberjacks()`` answers "is a *pending building* still
        short of wood?".  That is the right question for the *gather
        planner* (it decides whether an idle villager should chop), but it
        is the wrong question for the *worker-protection* rule in
        ``_send_workers_toward_resources``: there the question is "does this
        lumberjack still have a job?".

        The two differ on the res ruleset: there is no farm and no mill, so
        the only wood commitment is the barracks (9 wood).  With the wood
        cap at 3 the choppers sat at exactly 3 forever, the barracks' 9
        wood were paid after a couple of minutes, and yet every chopper
        stayed "reserved" -- so the gold pass could never move a single one
        of them onto the gold mine.  Gold stayed at 2 for nine and a half
        minutes, the barracks was never paid and the AI never attacked.

        So: a lumberjack is needed while the wood stockpile is still short
        of *any* pending wood commitment (building, replant, age-up farms).
        Once the wood is banked, the chopper is free to mine gold.
        """
        res = getattr(self, "resources", None) or ()
        wood = res[1] if len(res) > 1 else 0
        if self._wood_below_pending_building():
            return True
        if self._need_wood_for_age_up_farms():
            return True
        replant = self._cultivate_missing_wood()
        if replant and wood < replant:
            return True
        reserve = self._plan_expensive_wood_reserve(ignore_age_defer=True)
        if reserve and wood < reserve:
            return True
        trainer_w = self._owned_trainer_wood_need()
        if trainer_w and wood < trainer_w:
            return True
        return False

    def _wood_dropoff_place(self):
        """Town-center / lumber-mill square; chop near here when barracks wood is short."""
        origin = self._builders_place() or self._worker_origin_for_gather()
        if origin is None:
            return None
        try:
            wh = self.nearest_warehouse(origin, "resource2")
        except Exception:
            wh = None
        place = getattr(wh, "place", None) if wh is not None else None
        return place or origin

    def _wood_almost_covers_plan_building(self):
        """True when one more short trip would pay barracks/range."""
        reserve = self._plan_expensive_wood_reserve(ignore_age_defer=True)
        if not reserve:
            return False
        res = getattr(self, "resources", None) or ()
        wood = res[1] if len(res) > 1 else 0
        if wood >= reserve:
            return False
        return wood + to_int("25") >= reserve

    def _worker_cargo_amount(self, worker, resource_type="resource2"):
        cargo = getattr(worker, "cargo", None)
        if not cargo or cargo[0] != resource_type:
            return 0
        try:
            return int(cargo[1] or 0)
        except (TypeError, ValueError):
            return 0

    def _worker_is_carrying(self, worker):
        """True if the worker holds cargo that would be lost by re-tasking it.

        Cancelling the order of a worker that already carries food/gold/wood
        throws that cargo away: the walk home restarts from zero.  On jl3 the
        AI issued 20 ``stop`` orders per minute per AI, most of them on
        ``bring_back`` workers (cargo 4479 / 9496 food), so the food income
        collapsed to ~20-40/min and the 500-food feudal click never came.
        """
        cargo = getattr(worker, "cargo", None)
        if not cargo:
            return False
        try:
            return int(cargo[1] or 0) > 0
        except (TypeError, ValueError):
            return False

    def _worker_is_returning_home(self, worker):
        """True if the worker's gather order is already walking cargo home."""
        # Look through the whole queue: an imperative head (boar lure
        # "attack") hides the live gather order behind it.
        o = self._worker_gather_order(worker)
        if o is None:
            return False
        return getattr(o, "mode", None) in ("bring_back", "store")

    def _force_wood_dropoff_if_plan_building_ready(self):
        """Send lumberjacks home when carried wood would pay barracks/range.

        jl3 empties a 75-wood pile and walks to a distant forest with the last
        15–25 wood still in cargo, so the 20-minute army-building check misses
        by a house.
        """
        reserve = self._plan_expensive_wood_reserve(ignore_age_defer=True)
        if not reserve:
            return
        res = getattr(self, "resources", None) or ()
        wood = res[1] if len(res) > 1 else 0
        if wood >= reserve:
            return
        carried = 0
        holders = []
        for u in getattr(self, "_workers", ()) or ():
            amt = self._worker_cargo_amount(u, "resource2")
            if amt <= 0:
                continue
            carried += amt
            holders.append(u)
        if not holders or wood + carried < reserve:
            return
        for u in holders:
            orders = getattr(u, "orders", None) or ()
            if orders and getattr(orders[0], "keyword", None) == "gather":
                mode = getattr(orders[0], "mode", None)
                if mode in ("bring_back", "store"):
                    continue
                orders[0].mode = "bring_back"
                orders[0].storage = None
                continue
            target = self._choose_gather_target(u, resource_indices=[1])
            if target is not None:
                u.take_order(["gather", target.id])

    def _should_keep_farms_producing(self):
        """True if idle mills should recultivate.

        Pending production-building wood wins over a later expensive age-up:
        a 60-wood farm must not freeze archery after barracks is already up.
        Before the first expensive-food age is researched, keep farms even
        on watchdog/timer lines that are not themselves a ``get``.
        """
        return self._play_memo_get(
            (
                "keep_farms",
                getattr(self, "_line_nb", 0),
                tuple(getattr(self, "resources", None) or ()),
            ),
            self._should_keep_farms_producing_compute,
        )

    def _should_keep_farms_producing_compute(self):
        """True if idle mills should recultivate."""
        if self._before_first_expensive_food_age():
            return True
        res = getattr(self, "resources", None) or ()
        trainer_w = self._owned_trainer_wood_need()
        wood = res[1] if len(res) > 1 else 0
        if trainer_w and wood < trainer_w:
            return False
        _pg, pw = self._plan_next_production_building_cost(ignore_age_defer=True)
        if pw and len(res) > 1 and res[1] < pw:
            # Unpaid archery still wins; an unplaceable next-age workshop must not
            # freeze farms — unless that age is already researching.
            if not (
                self._age_up_needs_food()
                and not self._has_startable_plan_production_building()
                and not self._age_click_in_progress()
            ):
                food_need = self._owned_trainer_food_need()
                food = res[2] if len(res) > 2 else 0
                if food_need and food < food_need:
                    return True
                return False
        if self._age_up_needs_food():
            # Castle food must not recultivate farms while any_buildings still
            # needs a wood-cost unlock (blacksmith): farms eat the 150 wood.
            need_w = self._next_plan_phase_building_wood_need()
            wood = res[1] if len(res) > 1 else 0
            if need_w and wood < need_w:
                return False
            return True
        food_need = self._owned_trainer_food_need()
        food = res[2] if len(res) > 2 else 0
        return bool(food_need) and food < food_need

    def _next_plan_phase_building_wood_need(self):
        """Wood to place the next any_buildings unlock for the planned age-up."""
        from .worldrequirements import (
            ANY_BUILDINGS,
            count_owned_buildings_of_group,
            iter_unmet_building_candidates,
            parse_requirement_clauses,
        )

        if not self._should_click_plan_phase():
            return 0
        phases = self._plan_unmet_phase_names(lookahead=True)
        if not phases:
            return 0
        pc = rules.unit_class(phases[0])
        if pc is None:
            return 0
        buildable = self._worker_buildable_type_names()
        land_only = not self._map_has_water()
        # Use full requirement counts (not missing_requirement_clauses): that
        # helper already subtracts owned buildings, so owned>=missing_count would
        # wrongly treat "need 1 more of 2" as satisfied.
        for clause in parse_requirement_clauses(
            getattr(pc, "requirements", ()) or ()
        ):
            if clause[0] != ANY_BUILDINGS:
                continue
            _, count, group = clause
            if count_owned_buildings_of_group(self, group) >= count:
                continue
            for r in iter_unmet_building_candidates(self, group):
                if land_only and self._type_needs_water(r):
                    continue
                eq = self.equivalent(r) if isinstance(r, str) else r
                if r not in buildable and eq not in buildable:
                    continue
                if self.nb(r) > 0 or self.future_nb(r) > 0:
                    continue
                if self.nb(eq) > 0 or self.future_nb(eq) > 0:
                    continue
                uc = rules.unit_class(r)
                cost = getattr(uc, "cost", None) or () if uc is not None else ()
                wood = cost[1] if len(cost) > 1 else 0
                if wood:
                    return wood
        return 0

    def _plan_wants_unbuilt_wood_building(self, ignore_age_defer=False):
        """True if the current get line still needs a wood-cost production building."""
        return self._plan_wood_building_cost(ignore_age_defer=ignore_age_defer) > 0

    def _owns_get_line_production_building(self):
        """True if any get-line military production building is already up."""
        for name in self._iter_current_get_line_types():
            if self._is_worker_type_name(name):
                continue
            for maker in rules.get_makers(name) or ():
                if self.nb(maker) > 0:
                    return True
        return False

    def _has_startable_plan_production_building(self):
        """True if a get-line production building can be placed with current ages."""
        return self._play_memo_get(
            ("has_startable", getattr(self, "_line_nb", 0)),
            self._has_startable_plan_production_building_compute,
        )

    def _has_startable_plan_production_building_compute(self):
        if self._saving_food_for_age():
            return False
        # Pending makers already skip unmet ages; do not re-check full
        # requirements (town_center etc.) — stub AIs and the click-phase
        # test only model owned ages via ``upgrades``.
        return bool(self._pending_production_makers(ignore_age_defer=False))

    def _plan_get_maker_in_progress(self):
        """True if a get-line production building is already under construction."""
        nb = getattr(self, "nb", None)
        future_nb = getattr(self, "future_nb", None)
        if not callable(nb) or not callable(future_nb):
            return False
        for name in self._iter_current_get_line_types():
            if self._is_worker_type_name(name):
                continue
            for maker in rules.get_makers(name) or ():
                try:
                    if future_nb(maker) > nb(maker):
                        return True
                except Exception:
                    continue
        return False

    def _need_later_age_production_wood(self):
        """True when a castle-unlocked production building (workshop) still needs wood.

        Watchdog lines hide workshop from ``_has_startable_plan_production_building``
        after feudal barracks/range/stable are already up.
        """
        return bool(
            self._wood_below_pending_building()
            and self._later_age_startable_production_wood()
        )

    def _trainer_blocked_by_later_age_wood(self, type_name):
        """True if this trainer would spend wood still needed for workshop.

        Monastery costs 175 wood and is startable in the same age as workshop
        (200 wood). ``get(monk)`` must not place it first and dump the stash.
        """
        later = self._later_age_startable_production_wood()
        if not later:
            return False
        uc = (
            rules.unit_class(type_name)
            if isinstance(type_name, str)
            else type_name
        )
        if uc is None:
            return False
        trains = rules.class_rules_attr(uc, "can_train", ()) or ()
        if not trains:
            return False
        cost = getattr(uc, "cost", None) or ()
        wood_cost = cost[1] if len(cost) > 1 else 0
        if wood_cost <= 0:
            return False
        if wood_cost >= later:
            return False
        return True

    def _should_hold_extra_workers(self, n_workers, worker_type):
        """Stop extra villagers only when they spend the stockpile we are saving."""
        if n_workers < 6:
            return False
        phases = self._plan_unmet_phase_names()
        if self._saving_food_for_age() and phases:
            pc = rules.unit_class(phases[0])
            cost = getattr(pc, "cost", None) if pc is not None else None
            if cost and self.missing_resources(cost):
                return True
        later = self._plan_unmet_phase_names(lookahead=True)
        if n_workers >= 8 and later and self._phase_saves_food(later[0]):
            pc = rules.unit_class(later[0])
            cost = getattr(pc, "cost", None) if pc is not None else None
            if cost and self.missing_resources(cost):
                wt = rules.unit_class(worker_type) if worker_type else None
                wcost = getattr(wt, "cost", None) or ()
                food = wcost[2] if len(wcost) > 2 else 0
                need = cost[2] if len(cost) > 2 else 0
                have = 0
                res = getattr(self, "resources", None) or ()
                if len(res) > 2:
                    have = res[2]
                if food and need and have - food < need:
                    return True
        if n_workers >= 8:
            trainer_food = self._owned_trainer_food_need()
            if trainer_food and worker_type:
                wt = rules.unit_class(worker_type)
                wcost = getattr(wt, "cost", None) or ()
                food = wcost[2] if len(wcost) > 2 else 0
                have = 0
                res = getattr(self, "resources", None) or ()
                if len(res) > 2:
                    have = res[2]
                if food and have - food < trainer_food:
                    return True
        if not worker_type or not self._plan_expensive_wood_reserve():
            return False
        wt = rules.unit_class(worker_type)
        wcost = getattr(wt, "cost", None) or ()
        spends_gold = bool(wcost) and wcost[0]
        spends_wood = len(wcost) > 1 and wcost[1]
        if not spends_gold and not spends_wood:
            return False
        return self._would_spend_past_plan_building(wcost)

    def _wood_gather_worker_cap(self, n_workers):
        """How many workers to put on wood.

        The dark age used to be hard-capped at 2 lumberjacks "while saving
        food", but the AI also needs wood for the farms (60 wood per replant)
        and for the next wave's barracks (175 wood).  With 2 lumberjacks the
        whole wood income was smaller than a single farm replant, so on jl3 no
        villager ever held an axe and the food engine died after the first
        harvest.
        """
        n_w = max(1, int(n_workers or 0))
        # The farm replant (AoE2 farm: 60 wood) is a *hard* requirement of the
        # food engine: an empty farm yields nothing, so every villager on it
        # harvests zero food.  jl3: the farms sat at 0 food with ``mode=auto``
        # for the whole game because the wood crew (capped at 2) could never
        # save up 60 wood -- and with the food engine dead the 500-food
        # feudal click never came and the AI never attacked.
        #
        # So the replant is paid *before* the next production building: the
        # barracks can wait a couple of minutes, a dead farm cannot.
        #
        # This is a *dark age* rule only.  Once a later wave is running (the
        # AoE2 castle wave needs 800 food and the archery/barracks wood is
        # paid), a tight wood crew starves the farms again -- and the wood
        # cap must grow so the replant and the next building both get paid
        # (test_harvest_grown_farms_before_more_wood expects >= 5 choppers
        # with 10 villagers while an empty farm waits to be replanted).
        if self._before_first_expensive_food_age():
            replant = self._cultivate_missing_wood()
            if replant:
                res = getattr(self, "resources", None) or ()
                wood = res[1] if len(res) > 1 else 0
                if wood < replant:
                    # Not enough wood yet: keep enough choppers to get there.
                    #
                    # Two choppers gather 60 wood in ~2.5 minutes (0.39 wood/s
                    # each).  The old cap was ``(n_w * 3) // 5``, which put 4 of
                    # 8 villagers on wood for a 60-wood replant and starved the
                    # farms -- and the farms are what feed the 500-food feudal
                    # click (jl1: 4 choppers vs 3 farmers; jl3: 7 choppers vs 5
                    # farmers).
                    return 2
        if self._before_first_expensive_food_age():
            reserve = self._plan_expensive_wood_reserve(ignore_age_defer=True)
            if reserve:
                # The dark-age reserve is the *barracks* (175 wood) alone now
                # (the farm / mill wood is a demand, not a reserve), so it
                # stays unmet for a long time.
                #
                # Food is what gates the first military wave, so the wood cap
                # must stay small (2 villagers) until the food engine is
                # actually producing.  Once farms yield regularly the cap can
                # grow, because the wood reserve is then paid by 2 choppers
                # at 0.39 food/s -> ~23 wood/min each.
                if self._food_engine_running():
                    return max(2, (n_w * 2) // 5)
                return 2
            return 2
        reserve = self._plan_expensive_wood_reserve(ignore_age_defer=True)
        if reserve:
            # Once the stockpile already covers the pending building, a
            # huge wood crew is pure waste: WC3 b2 kept 5 of 7-9 workers
            # chopping (wood 196-738, reserve only 50) while 2 miners
            # could never afford a 135-200 gold soldier and the barracks
            # stood idle.  Only keep a big crew while wood is still short
            # of the reserve (AoE2 workshop/barracks cases above).
            res = getattr(self, "resources", None) or ()
            wood = res[1] if len(res) > 1 else 0
            if wood >= reserve:
                return max(2, n_w // 5)
            return max(5, (n_w * 3) // 4)
        if self._need_wood_for_age_up_farms():
            return max(5, (n_w * 2) // 3)
        return max(3, n_w // 2)

    def _owned_trainer_food_need(self):
        """Food to train one still-wanted get-line soldier from an owned building."""
        return self._play_memo_get(
            ("trainer_food", getattr(self, "_line_nb", 0)),
            self._owned_trainer_food_need_compute,
        )

    def _owned_trainer_wood_need(self):
        """Wood to train one still-wanted get-line soldier from an owned building."""
        return self._play_memo_get(
            ("trainer_wood", getattr(self, "_line_nb", 0)),
            self._owned_trainer_wood_need_compute,
        )

    def _owned_trainer_food_need_compute(self):
        return self._owned_trainer_resource_need_compute(2)

    def _owned_trainer_wood_need_compute(self):
        return self._owned_trainer_resource_need_compute(1)

    def _plan_unit_gold_need(self):
        """Gold still missing to train the current get line's soldiers.

        AoE2 soldiers cost gold (militia 20, aoe_archer 45).  Without this the
        gather planner only ever saw *buildings* as gold sinks (barracks costs
        0 gold), so the gold ratio stayed at ``have/40`` and no villager ever
        walked to a gold mine -- the get line could never complete because
        4 militia + 8 aoe_archer need 440 gold.
        """
        return self._play_memo_get(
            ("unit_gold_need", getattr(self, "_line_nb", 0)),
            self._plan_unit_gold_need_compute,
        )

    def _plan_unit_gold_need_compute(self):
        nb = getattr(self, "nb", None)
        if not callable(nb):
            return 0
        try:
            line = self._plan[self._line_nb]
        except Exception:
            return 0
        if not isinstance(line, str) or not line.startswith("get "):
            return 0
        need = 0
        n = 1
        for token in str(line).split()[1:]:
            if re.match("^[0-9]+$", token):
                n = int(token)
                continue
            wanted = self.equivalent(token)
            if self._is_worker_type_name(wanted):
                n = 1
                continue
            uc = rules.unit_class(wanted)
            cost = getattr(uc, "cost", None) or ()
            gold = cost[0] if cost else 0
            if gold <= 0:
                continue
            try:
                have = nb(wanted)
            except Exception:
                have = 0
            missing = max(0, n - have)
            if missing:
                need += missing * gold
            n = 1
        return need

    def _owned_trainer_resource_need_compute(self, res_index):
        """Cost of one still-wanted get-line soldier from an owned building."""
        best = 0
        nb = getattr(self, "nb", None)
        if not callable(nb):
            return 0
        try:
            line = self._plan[self._line_nb]
        except Exception:
            return 0
        if not isinstance(line, str) or not line.startswith("get "):
            return 0
        wanted_amounts = []
        n = 1
        for token in str(line).split()[1:]:
            if re.match("^[0-9]+$", token):
                n = int(token)
                continue
            wanted = self.equivalent(token)
            if self._is_worker_type_name(wanted):
                n = 1
                continue
            uc = rules.unit_class(wanted)
            cost = getattr(uc, "cost", None) or ()
            amount = cost[res_index] if len(cost) > res_index else 0
            if amount > 0 and nb(wanted) < n:
                wanted_amounts.append((wanted, amount))
            n = 1
        if not wanted_amounts:
            return 0
        for u in getattr(self, "units", ()) or ():
            if not getattr(u, "is_a_building", False):
                continue
            trainables = set(effective_can_train(u) or ())
            if not trainables:
                continue
            for wanted, amount in wanted_amounts:
                if amount <= best:
                    continue
                match = wanted in trainables
                if not match:
                    for tn in trainables:
                        tc = rules.unit_class(tn)
                        if tc is None:
                            continue
                        if wanted == tn or wanted in getattr(
                            tc, "expanded_is_a", ()
                        ):
                            match = True
                            break
                if match:
                    best = amount
        return best

    def _plan_wants_food_from_owned_trainers(self):
        """True if an owned get-line building still needs a food-cost unit."""
        return self._owned_trainer_food_need() > 0

    def _ensure_plan_production_building(self, type_name):
        """Start a get-line maker that can be placed now (stables before castle)."""
        from .worldrequirements import requirements_satisfied

        buildable = self._worker_buildable_type_names()
        candidates = []
        for maker in rules.get_makers(type_name) or ():
            mc = rules.unit_class(maker)
            if mc is None:
                continue
            try:
                if issubclass(mc, Worker):
                    continue
            except TypeError:
                continue
            if self.nb(maker) > 0 or self.future_nb(maker) > 0:
                return True
            cost = getattr(mc, "cost", None) or ()
            if not any(c > 0 for c in cost):
                continue
            if not requirements_satisfied(self, getattr(mc, "requirements", ()) or ()):
                continue
            candidates.append(maker)
        if not candidates:
            return False
        for maker in candidates:
            if maker in buildable:
                return bool(self.get(1, maker))
        return bool(self.get(1, candidates[0]))

    def _plan_still_wants_trains_from(self, building):
        """True if the current ai.txt get line still needs units this building trains."""
        if not getattr(self, "_plan", None):
            return False
        try:
            line = self._plan[self._line_nb]
        except Exception:
            return False
        if not isinstance(line, str) or not line.startswith("get "):
            return False
        trainables = set(effective_can_train(building) or ())
        if not trainables:
            return False
        n = 1
        for token in line.split()[1:]:
            if re.match("^[0-9]+$", token):
                n = int(token)
                continue
            wanted = self.equivalent(token)
            if wanted in trainables and self.nb(wanted) < n:
                return True
            # Line-upgraded forms still count toward the semantic quota.
            wanted_cls = rules.unit_class(wanted)
            for tn in trainables:
                tc = rules.unit_class(tn)
                if tc is None or wanted_cls is None:
                    continue
                if tn == wanted or wanted in getattr(tc, "expanded_is_a", ()):
                    if self.nb(wanted) < n:
                        return True
            n = 1
        return False

    def idle_buildings_research(self):
        from .worldorders.production import AdvanceOrder, ResearchOrder

        plan_blocked_on_phase = self._saving_food_for_age()
        for u in self.units:
            if u.orders:
                continue
            # Finish get-line training before spending the building on tech,
            # unless the get line is waiting on an age we do not have yet.
            if self._plan_still_wants_trains_from(u) and not plan_blocked_on_phase:
                continue

            def _try_start(keyword, type_names, order_cls):
                names = list(type_names or ())
                if keyword == "research":
                    # Prefer unit-line unlocks; keep rules order otherwise.
                    names.sort(
                        key=lambda n: 0
                        if int(
                            getattr(self.unit_class(n), "line_upgrade", 0) or 0
                        )
                        else 1
                    )
                # Research: keep a 4x stockpile so cheap techs do not drain the
                # last resources. Age-up must fire at 1x cost (feudal is 500 food).
                stockpile = 3 if keyword == "research" else 0
                for t in names:
                    unit_type = self.unit_class(t)
                    if unit_type is None:
                        continue
                    if not order_cls.is_allowed(u, t):
                        continue
                    if (
                        not self.future_nb([t])
                        and not self.missing_resources(unit_type.cost)
                        and self.potential(unit_type.cost) > stockpile
                    ):
                        cost = getattr(unit_type, "cost", None) or ()
                        if keyword == "research" and self._spend_would_block_age_up(
                            cost
                        ):
                            continue
                        reserve = self._plan_expensive_wood_reserve(
                            ignore_age_defer=True
                        )
                        farm_w = self._age_up_farm_wood_reserve()
                        if (
                            keyword == "research"
                            and len(cost) > 1
                            and cost[1] > 0
                            and (
                                (
                                    reserve
                                    and self.resources[1] < to_int("200")
                                )
                                or (
                                    farm_w
                                    and self.resources[1] - cost[1] < farm_w
                                )
                            )
                        ):
                            continue
                        u.take_order([keyword, t])
                        return True
                return False

            if plan_blocked_on_phase:
                if _try_start(
                    "advance", getattr(u, "can_advance", ()) or (), AdvanceOrder
                ):
                    continue
                if _try_start("research", u.can_research, ResearchOrder):
                    continue
            else:
                if _try_start("research", u.can_research, ResearchOrder):
                    continue
                _try_start(
                    "advance", getattr(u, "can_advance", ()) or (), AdvanceOrder
                )

    def _is_powerful_enough(self, units, place):
        # sometimes population limit prevents units with more than 1 population cost
        # _attack_ratio is the % of enemy menace required before attacking; a
        # lower value (set from ai.txt) makes the AI commit to fights sooner.
        if self.used_population < self.world.population_limit - 5:
            ratio = self._attack_ratio
        else:
            ratio = min(100, self._attack_ratio)
        return (
            sum(u.menace for u in units if u.speed > 0 and isinstance(u, Soldier))
            > self.enemy_menace(place) * ratio // 100
        )

    def _send_workers_to_forgotten_building_sites(self):
        for site in self._building_sites:
            if getattr(site, "_self_construct", False):
                continue
            if not getattr(site, "is_repairable", False):
                continue
            if not any(worker_can_repair(u) for u in self._workers):
                continue
            if not [
                u for u in self._workers if u.orders and u.orders[0].target == site
            ]:
                self.order(4, Worker, ["repair", site.id], requisition=True, near=site)
                break

    def _can_afford_production_cost(self, unit_or_class):
        if hasattr(unit_or_class, "type"):
            unit_class = unit_or_class.type
        else:
            unit_class = unit_or_class
        cost = getattr(unit_class, "production_cost", None)
        if not cost:
            return True
        return not self.missing_resources(cost)

    def _deposit_resource_index(self, deposit):
        if not isinstance(deposit, Deposit):
            return None
        return self._target_resource_index(deposit)

    def _target_resource_index(self, target):
        resource_type = getattr(target, "resource_type", None)
        if resource_type == "resource1":
            return 0
        if resource_type == "resource2":
            return 1
        if resource_type == "resource3":
            return 2
        if resource_type and resource_type.startswith("resource"):
            try:
                return int(resource_type[8:]) - 1
            except ValueError:
                return None
        return None

    def _resource_need_ratio(self, resource_index):
        """Lower ratio = more urgently needed relative to the low threshold."""
        return self._play_memo_get(
            ("need_ratio", resource_index),
            lambda: self._resource_need_ratio_compute(resource_index),
        )

    def _resource_need_ratio_compute(self, resource_index):
        if resource_index is None or resource_index >= len(self.resources):
            return 999.0
        have = self.resources[resource_index]
        pg, pw = self._plan_next_production_building_cost(ignore_age_defer=True)
        # Pending production wood beats nearby farms so archery is not starved
        # while a later expensive age-up is also missing food.
        if resource_index == 1 and self._keep_lumberjacks():
            if not (
                self._age_up_needs_food()
                and self._has_harvestable_food_buildings()
                and not self._need_wood_for_age_up_farms()
            ):
                return -3.0
        if resource_index == 0 and pg and have < pg:
            return -2.5
        # Gold for the get line's soldiers (militia/aoe_archer).  Buildings
        # cost no gold, so without this the ratio stayed at have/40 and no
        # villager ever mined: 4 militia + 8 aoe_archer need 440 gold.
        if resource_index == 0:
            gold_need = self._plan_unit_gold_need()
            if gold_need and have < gold_need:
                return -2.0
        age_missing = self._age_up_missing_resource_types()
        if resource_index == 0 and "resource1" in age_missing:
            return -2.0
        if resource_index == 2 and "resource3" in age_missing:
            return -1.0
        need = self._owned_trainer_food_need()
        if resource_index == 2 and need and have < need:
            return -1.0
        threshold = max(1, self._resource_low_threshold(resource_index))
        return have / threshold

    def _worker_can_gather_deposit(self, worker, deposit):
        allowed = getattr(worker, "can_gather_deposit", None) or []
        if "all" in allowed:
            return True
        type_name = getattr(deposit, "type_name", None)
        return type_name in allowed

    def _pick_nearest_reachable(
        self, origin, candidates, plane="ground", avoid=True, top_k=12, scan_rest=True,
        place_of=None,
    ):
        """欧氏距离预排序后，按序 A* 直到找到第一个可达目标。

        对齐 nearest_warehouse 的预筛思路：避免 AI 对全部矿点/猎物
        做 O(n) 次 shortest_path_distance_to。默认最多探测 top_k 个；
        ``scan_rest=True`` 时若都不可达再扫描剩余。采集路径应关扫描，
        因为调用方已有欧氏回退，全表 A* 在 cw1 上约 50 次/次挑选。
        ``place_of``：可选，返回寻路方格（岸边鱼用相邻陆地）。
        """
        if origin is None or not candidates:
            return None

        def _place(o):
            if place_of is not None:
                p = place_of(o)
                if p is not None:
                    return p
            return getattr(o, "place", None)

        scored = []
        ox = origin.x
        oy = origin.y
        for o in candidates:
            place = _place(o)
            if place is None:
                continue
            try:
                euclid = square_of_distance(ox, oy, place.x, place.y)
            except Exception:
                euclid = 0
            # 稳定的 tie-break：两矿同距时按 o.id、再按方格坐标排。
            # 旧代码用 ``id(o)``（内存地址）作第三排序键 —— 跨进程
            # ASLR 会让地址不同，于是同距离的矿点顺序随机、工人分配
            # 随机、战斗随机：同一个 seed 在不同进程里能差出 600 秒。
            oid = o.id
            if oid is None:
                oid = 0
            tie = (getattr(place, "x", 0), getattr(place, "y", 0))
            scored.append((euclid, oid, tie, o, place))
        if not scored:
            return None
        scored.sort(key=lambda t: (t[0], t[1], t[2]))
        # Same square is always reachable; _shortest_path_to(self, self) is 0
        # but skipping the call avoids cache/decorator overhead in the gather loop.
        for _, _, _, o, place in scored:
            if place is origin:
                return o
        sw = getattr(getattr(self, "world", None), "square_width", 0) or 0
        adj_limit = sw * sw if sw else 0
        adjacent = getattr(self, "_warehouse_places_adjacent", None)
        if adj_limit and callable(adjacent):
            for euclid, _, _, o, place in scored:
                if euclid > adj_limit:
                    break
                try:
                    if adjacent(origin, place):
                        return o
                except Exception:
                    continue
        limit = top_k if top_k > 0 else len(scored)
        for _, _, _, o, place in scored[:limit]:
            dist = origin.shortest_path_distance_to(
                place, self, plane, avoid=avoid
            )
            if dist is not None and dist < float("inf"):
                return o
        if scan_rest:
            for _, _, _, o, place in scored[limit:]:
                dist = origin.shortest_path_distance_to(
                    place, self, plane, avoid=avoid
                )
                if dist is not None and dist < float("inf"):
                    return o
        return None

    def _worker_origin_for_gather(self):
        origin = self._builders_place()
        if origin is None:
            for u in self._workers:
                origin = self._world_place_for_unit(u)
                if origin is not None:
                    break
        return origin

    def _reachable_deposits(
        self, from_place, resource_index=None, worker=None, first_only=False
    ):
        if from_place is None:
            return []
        # Per-play() memo: the same (origin, resource, worker) question is
        # asked repeatedly within one AI turn (remote-expansion checks,
        # has-reachable probes).  The expensive parts -- the candidate
        # scan and the amphibious-crossing search for every unreachable
        # deposit -- are pure functions of perception/memory and the
        # path caches *within* the turn, so caching the answer (a copy)
        # is equivalent.  ``first_only`` is part of the key: a truncated
        # answer must never be served for a full-list request.
        _memo = getattr(self, "_play_memo", None)
        _memo_key = None
        if _memo is not None:
            try:
                _ri_key = (
                    tuple(resource_index)
                    if isinstance(resource_index, (list, tuple))
                    else resource_index
                )
                _memo_key = (
                    "reach_dep",
                    id(from_place),
                    _ri_key,
                    id(worker) if worker is not None else 0,
                    bool(first_only),
                )
                _hit = _memo.get(_memo_key)
                if _hit is not None:
                    return list(_hit)
            except TypeError:
                _memo_key = None
        # Shared candidate scan: _known_ok_deposits() is already memoised
        # per play() turn and contains exactly the Deposit objects passing
        # _gather_target_ok over perception+memory (the predicate this
        # method used to re-apply by walking both sets on every call --
        # 9M _consider calls / 5min window, mostly re-scanning the same
        # sets once per resource index).  The per-worker place/index
        # resolution is memoised alongside it; only the Euclidean sort
        # (origin-dependent) runs per call.  _gather_target_ok is
        # re-applied so a stubbed _known_ok_deposits cannot smuggle in
        # deposits the old scan would have rejected.
        def _scan():
            base = []
            for o in self._known_ok_deposits():
                if not isinstance(o, Deposit) or not self._gather_target_ok(o):
                    continue
                idx = self._deposit_resource_index(o)
                if worker is not None and not self._worker_can_gather_deposit(
                    worker, o
                ):
                    continue
                place = Worker.gather_path_place_for_plane(o, "ground")
                if worker is not None:
                    place = Worker.gather_stand_place(worker, o) or place
                if place is None:
                    continue
                oid = o.id
                if oid is None:
                    oid = 0
                # 稳定的 tie-break（见 ``_pick_nearest_reachable``）：不用
                # ``id(o)``（内存地址），跨进程会变，导致同距离矿点顺序随机。
                tie = (getattr(place, "x", 0), getattr(place, "y", 0))
                base.append((idx, oid, tie, o, place))
            return base

        candidates = []
        for idx, oid, tie, o, place in self._play_memo_get(
            ("reach_dep_scan", id(worker) if worker is not None else 0), _scan
        ):
            if resource_index is not None and idx != resource_index:
                continue
            try:
                euclid = square_of_distance(
                    from_place.x, from_place.y, place.x, place.y
                )
            except Exception:
                euclid = 0
            candidates.append((euclid, oid, tie, o, place))
        candidates.sort(key=lambda t: (t[0], t[1], t[2]))
        # On a land-only map find_amphibious_crossing can never succeed
        # (no water neighbours), so skip its shore scan per unreachable
        # deposit.  When there is no world at all (duck-typed stubs) keep
        # the old behaviour and still ask.
        _want_amphibious = True
        if getattr(self, "world", None) is not None:
            try:
                _want_amphibious = bool(self._map_has_water())
            except Exception:
                _want_amphibious = True
        found = []
        for _, _, _, o, place in candidates:
            if place is from_place:
                dist = 0
            else:
                dist = from_place.shortest_path_distance_to(place, self, avoid=True)
            if dist is not None and dist < float("inf"):
                found.append((dist, o, "ground"))
            elif _want_amphibious and find_amphibious_crossing(from_place, place, self):
                found.append((float("inf"), o, "amphibious"))
            else:
                continue
            if first_only:
                break
        found.sort(key=lambda x: (0 if x[2] == "ground" else 1, x[0]))
        result = [(o, mode) for _, o, mode in found]
        if _memo_key is not None and _memo is not None:
            try:
                _memo[_memo_key] = list(result)
            except TypeError:
                pass
        return result

    def _has_reachable_deposit(self, resource_index):
        # Existence only: stop at the first reachable deposit (AoE2 cw1 has
        # dozens of trees; a full A* pass was ~70ms per call).
        memo = getattr(self, "_play_memo", None)
        key = ("has_reach_dep", resource_index)
        if memo is not None and key in memo:
            return memo[key]
        result = bool(
            self._reachable_deposits(
                self._worker_origin_for_gather(),
                resource_index,
                first_only=True,
            )
        )
        if memo is not None:
            memo[key] = result
        return result

    def _resource_low_threshold(self, resource_index):
        # Food threshold 150 only if this ruleset has an expensive-food age-up.
        # Cheap gold/wood ages (default res) keep the generic 40 so farms do
        # not spend the barracks stash.
        return self._play_memo_get(
            ("low_thr", resource_index),
            lambda: self._resource_low_threshold_compute(resource_index),
        )

    def _resource_low_threshold_compute(self, resource_index):
        if resource_index == 2:
            if self._age_up_needs_food():
                phases = self._plan_unmet_phase_names(lookahead=True)
                if phases:
                    need = self._phase_food_cost(phases[0])
                    if need:
                        return need
            if self._ruleset_has_expensive_food_age():
                return to_int("150")
        return to_int("40")

    def _storage_type_for_resource(self, resource_index):
        names = self._storage_building_type_names(resource_index)
        if not names:
            return None
        # Prefer a dedicated store (single resource) when one exists.
        dedicated = []
        multi = []
        for name in names:
            uc = rules.unit_class(name)
            stores = getattr(uc, "storable_resource_types", ()) or ()
            if len(stores) == 1:
                dedicated.append(name)
            else:
                multi.append(name)
        return (dedicated or multi)[0]

    def _has_storage_for_resource(self, resource_index):
        """True if any building (incl. sites) can store this resource type."""
        resource_type = f"resource{resource_index + 1}"
        for u in self.units:
            if resource_type in getattr(u, "storable_resource_types", ()):
                return True
            site_type = getattr(u, "type", None)
            if site_type is not None and resource_type in getattr(
                site_type, "storable_resource_types", ()
            ):
                return True
        return False

    def _ensure_deposit_supply(self, resource_index):
        storage = self._storage_type_for_resource(resource_index)
        # Townhall already stores wood: demanding lumbermill while wood is missing
        # recurses (lumbermill costs wood → gather → ensure lumbermill → …).
        if (
            storage
            and self.nb(storage) == 0
            and self.future_nb(storage) == 0
            and not self._has_storage_for_resource(resource_index)
        ):
            sc = rules.unit_class(storage)
            cost = getattr(sc, "cost", None) or () if sc is not None else ()
            stores = (
                tuple(getattr(sc, "storable_resource_types", ()) or ())
                if sc is not None
                else ()
            )
            if not self._warehouse_spend_blocked_by_wood_reserve(cost, stores=stores):
                self.get(1, storage)
        self._try_remote_deposit_expansion(resource_index)

    def _send_workers_to_gather_amphibious(self, workers, deposit):
        if not workers or deposit is None:
            return []
        sent = self._send_ground_units_amphibious(workers, deposit.place)
        for u in sent:
            u.take_order(["gather", deposit.id], forget_previous=False)
        return sent

    def _try_send_worker_to_gather_amphibious(self, worker, target):
        if not isinstance(target, Deposit):
            return False
        if not self._worker_can_gather_deposit(worker, target):
            return False
        origin = self._world_place_for_unit(worker)
        if origin is None:
            return False
        dist = origin.shortest_path_distance_to(target.place, self, avoid=True)
        if dist is not None and dist < float("inf"):
            return False
        if not find_amphibious_crossing(origin, target.place, self):
            return False
        if not self._available_water_transports():
            return False
        return bool(self._send_workers_to_gather_amphibious([worker], target))

    def _try_remote_deposit_expansion(self, resource_index):
        """Ferry peasants across water when a resource is low but only offshore."""
        if not self._map_has_water():
            return False
        if self.resources[resource_index] >= self._resource_low_threshold(resource_index):
            return False
        origin = self._worker_origin_for_gather()
        if origin is None:
            return False
        deposits = self._reachable_deposits(origin, resource_index)
        if any(mode == "ground" for _, mode in deposits):
            return False
        amphib = [(o, m) for o, m in deposits if m == "amphibious"]
        if not amphib or not self._available_water_transports():
            return False
        deposit = amphib[0][0]
        idle = [
            u
            for u in self._workers
            if is_ground_worker(u)
            and not u.orders
            and self._worker_can_gather_deposit(u, deposit)
        ]
        if not idle:
            return False
        if not self._send_workers_to_gather_amphibious(idle[:4], deposit):
            return False
        storage = self._storage_type_for_resource(resource_index)
        if (
            storage
            and self.nb(storage) == 0
            and self.future_nb(storage) == 0
            and not self._has_storage_for_resource(resource_index)
        ):
            sc = rules.unit_class(storage)
            cost = getattr(sc, "cost", None) or () if sc is not None else ()
            stores = (
                tuple(getattr(sc, "storable_resource_types", ()) or ())
                if sc is not None
                else ()
            )
            if not self._warehouse_spend_blocked_by_wood_reserve(cost, stores=stores):
                self.get(1, storage)
        return True

    def _resource_building_types(self, resource_type):
        """Return buildable building type names that produce the given resource."""
        result = []
        worker_name = self._primary_worker_type_name()
        peasant_class = rules.unit_class(worker_name) if worker_name else None
        buildables = (
            rules.class_rules_attr(peasant_class, "can_build", ())
            if peasant_class is not None
            else self._worker_buildable_type_names()
        )
        for name in buildables:
            uc = rules.unit_class(name)
            if uc is None:
                continue
            if getattr(uc, "production_type", None) != resource_type:
                continue
            if not (
                getattr(uc, "auto_cultivate", 0)
                or getattr(uc, "auto_production", 0)
            ):
                continue
            result.append(name)
        return result

    def _target_resource_building_count(self, resource_index):
        workers = max(1, len(self._workers))
        if resource_index == 2:
            n = max(2, workers // 4)
            # Castle is 800 food: one 175-food cycle on 4 farms is ~700 and
            # still dies if recultivate wood is spent elsewhere.
            if self._age_up_needs_food() and not self._wood_below_pending_building():
                n = max(n, max(6, workers // 2))
            # While the plan is *blocked* on the food-costing age the AI must
            # bank 500 food, and the only renewable source is the farm.
            # Two farms are not enough: a farm that empties costs 60 wood to
            # replant, and the replant only pays off after the next harvest.
            # jl3: the britons AI had 0 farms and the food stalled at 335.
            if self._saving_food_for_age():
                n = max(n, max(4, workers // 2))
            return n
        if resource_index == 0:
            return max(1, workers // 8)
        return 1

    def _maintain_resource_buildings(self):
        low = []
        for i, amount in enumerate(self.resources):
            threshold = self._resource_low_threshold(i)
            if amount >= threshold:
                continue
            producers = self._resource_building_types(f"resource{i + 1}")
            if producers:
                can_run = any(
                    self._can_afford_production_cost(rules.unit_class(name))
                    or (
                        # food/cultivate often needs wood (resource2)
                        i == 2 and self._has_reachable_deposit(1)
                    )
                    for name in producers
                    if rules.unit_class(name) is not None
                )
                if not can_run:
                    continue
            low.append(i)
        if low:
            self._ensure_resource_buildings(low)

    def _ensure_resource_buildings(self, missing_indices):
        for i in missing_indices:
            self._ensure_deposit_supply(i)
        for i in missing_indices:
            resource_type = f"resource{i + 1}"
            target = self._target_resource_building_count(i)
            for type_name in self._resource_building_types(resource_type):
                t = rules.unit_class(type_name)
                if t is None:
                    continue
                if self.future_nb([type_name]) >= target:
                    continue
                if self.missing_resources(t.cost):
                    continue
                if self._would_spend_past_plan_building(
                    t.cost, ignore_age_defer=True
                ):
                    continue
                if i == 2 and self._should_defer_food_building_expansion(t.cost):
                    continue
                # AoE2 farm requires a mill (``requirements mill``), and the
                # mill is *not* a food producer itself (its production_type is
                # resource1/wood), so ``_resource_building_types("resource3")``
                # never returns it.  Without this the AI kept trying to build
                # a farm it could never place: on jl3 every AI ended up with
                # 0 farms and starved before the 500-food feudal click.
                if not self._ensure_farm_provider_building(t):
                    continue
                self.build_or_train_or_upgradeto_or_summon(t)
                return

    def _ensure_farm_provider_building(self, building_type):
        """Make sure the requirement chain of a food building is in place.

        Returns True when the AI may go ahead and build *building_type*.
        For an AoE2 farm that means a mill must exist (or be on its way);
        otherwise the build order is dropped and the AI keeps no food source
        at all.
        """
        from .worldrequirements import requirements_satisfied

        if getattr(building_type, "type_name", None) != "farm":
            return True
        if requirements_satisfied(self, getattr(building_type, "requirements", ()) or ()):
            return True
        # The farm needs a mill: build one (100 wood) before the farm.
        for mill_name in self._worker_buildable_type_names():
            mill = rules.unit_class(mill_name)
            if mill is None:
                continue
            # The provider is the semantic ``mill`` itself or a civ shell that
            # expands to it (``frank_mill``).  The base ``mill`` does *not*
            # list itself in ``expanded_is_a``, so the name has to be checked
            # separately — otherwise no provider is ever found and the farm
            # build order is silently dropped (jl3: 0 farms for every AI).
            parents = set(getattr(mill, "expanded_is_a", ()) or ())
            parents.update(getattr(mill, "is_a", ()) or ())
            if mill_name != "mill" and "mill" not in parents:
                continue
            if self.nb(mill_name) > 0 or self.future_nb([mill_name]) > 0:
                return True
            if self.missing_resources(getattr(mill, "cost", None) or ()):
                return False
            self.build_or_train_or_upgradeto_or_summon(mill)
            return False
        return True

    def _idle_resource_buildings_produce(self):
        keep_farms = self._should_keep_farms_producing()
        for u in self.units:
            if not getattr(u, "is_a_building", False):
                continue
            if getattr(u, "auto_cultivate", 0):
                prod = getattr(u, "production_cost", None)
                if prod is None:
                    prod = getattr(getattr(u, "type", None), "production_cost", None)
                # A farm that still holds food needs no wood at all.  Only a
                # farm that has to be *replanted* can spend wood, and that
                # wood only comes due when the farm is actually empty.
                #
                # Evaluating the recultivation cost for a full farm made the
                # 60-wood replant look like it was stealing from the 175-wood
                # barracks reserve, so the farm's mode was cleared to None and
                # the farm died for good (jl3: every farm ended up
                # ``mode=None`` with 0 food, and the AI never clicked feudal).
                needs_replant = self._farm_needs_recultivate(u)
                steal_wood = False
                if needs_replant:
                    steal_wood = self._would_spend_past_plan_building(
                        prod, ignore_age_defer=True
                    )
                if not keep_farms or steal_wood:
                    # The engine restarts depleted farms between AI turns while
                    # current_production_mode is still "auto"; that 60 wood
                    # never lets archery reach 175.
                    #
                    # But flipping the mode to None is a one-way door: the farm
                    # can never recultivate again, so a single turn with short
                    # wood kills that farm forever.  On jl3 the 175-wood
                    # barracks reserve was unreachable (2 lumberjacks), so
                    # ``steal_wood`` was permanently true and *every* farm died
                    # (farm decisions: 14596 steal_wood skips, 0 starts).
                    # The food collapse then blocked the 500-food feudal click
                    # and the AI never attacked.
                    #
                    # So the mode is only cleared while the farm still has
                    # food to give, and it is restored as soon as the wood is
                    # back: a farm that ran dry must be able to replant.
                    if getattr(u, "current_production_mode", None) == "auto":
                        u.current_production_mode = None
                    continue
                if getattr(u, "is_producing", False) or u.orders:
                    continue
                # A farm whose mode was cleared earlier (short wood at that
                # moment) must be able to recultivate again.  This has to
                # happen *before* the qty check: the farm may already hold
                # food again (a villander brought some in), but without the
                # "auto" mode the engine never restarts its production cycle,
                # so it would sit full and idle for the rest of the game.
                if (
                    getattr(u, "current_production_mode", None) is None
                    and not getattr(u, "_user_manually_stopped", False)
                ):
                    u.current_production_mode = "auto"
                if getattr(u, "resource_qty", 0) > 0:
                    continue
                if not self._can_afford_production_cost(u):
                    continue
                u.take_order(["start_automatic_cultivate"])
            elif getattr(u, "auto_production", 0):
                if getattr(u, "is_producing", False) or u.orders:
                    continue
                if not self._can_afford_production_cost(u):
                    continue
                u.take_order(["auto_produce"])

    def _farm_needs_recultivate(self, u):
        """True if this auto-cultivate building will have to be replanted.

        The engine only restarts a depleted ``gather`` building when its
        buffer is **empty** (``resource_qty == 0`` — see
        ``worldunit/world_status_update.py``: ``resource_depleted = vol_max > 0
        and self.resource_qty == 0``).  A farm that still holds food needs no
        wood at all.

        An earlier version used ``qty < capacity``, i.e. "any farm that is not
        full".  That was wrong in the most damaging way: a farm holding 115 of
        its 175 food was judged as needing a 60-wood replant, so
        ``_idle_resource_buildings_produce`` computed ``steal_wood`` against
        the next-wave wood reserve, cleared the farm's ``auto`` mode, and the
        farm died for good (jl3: farms dropped from 175 food to 0 with
        ``mode=None`` and the AI's food income collapsed).

        So the condition has to match the engine exactly: empty means replant.
        """
        if getattr(u, "is_producing", False) or u.orders:
            return False
        qty = getattr(u, "resource_qty", 0)
        try:
            qty = int(qty or 0)
        except (TypeError, ValueError):
            return False
        return qty <= 0

    def _farm_recultivate_wood(self):
        """Wood one idle farm needs to be replanted (AoE2 farm: 60 wood).

        A farm is a ``gather`` building: it starts full (175 food), the
        villagers eat that, and then it sits empty until it is replanted.
        Replanting costs wood, so an AI that never banks that wood loses its
        whole food engine after the first harvest.
        """
        need = 0
        for u in getattr(self, "units", ()) or ():
            if not getattr(u, "auto_cultivate", 0):
                continue
            if not self._farm_needs_recultivate(u):
                continue
            prod = getattr(u, "production_cost", None)
            if prod is None:
                prod = getattr(getattr(u, "type", None), "production_cost", None)
            prod = prod or ()
            wood = prod[1] if len(prod) > 1 else 0
            if wood > need:
                need = wood
        return need

    def _cultivate_missing_wood(self):
        """Wood still needed to restart idle auto-cultivate buildings (farms)."""
        return self._farm_recultivate_wood()

    def _plan_needs_food(self):
        """True when the current plan line is waiting on food (any reason).

        Two different situations both mean "the AI is hungry":
        ``_age_up_needs_food()`` (the age click itself is missing food) and
        ``_saving_food_for_age()`` (the get line is blocked on an age that
        costs food).  Both need a *renewable* food source, so both must
        count when deciding whether the AI needs a farm.
        """
        if self._saving_food_for_age():
            return True
        return self._age_up_needs_food()

    def _food_building_wood_need(self):
        """Wood needed to build the next missing farm (AoE2 farm: 60 wood).

        ``_farm_recultivate_wood()`` only covers farms that *already exist*
        and are empty.  On jl3 the britons AI had **no farm at all**: the
        farm costs 60 wood, but wood was only ever requested for the plan's
        production building (barracks, already paid) or for re-cultivating
        an existing farm — a chicken-and-egg deadlock.  The AI therefore
        never got a renewable food source and its food stalled at ~335.

        This helper reports the wood needed to *build* the first missing
        farm, so ``Computer.gather`` can ask for wood and break the loop.
        """
        if not self._plan_needs_food():
            return 0
        target = self._target_resource_building_count(2)
        have = 0
        for u in getattr(self, "units", ()) or ():
            if getattr(u, "auto_cultivate", 0):
                have += 1
        if have >= max(1, target):
            return 0
        for type_name in self._resource_building_types("resource3"):
            t = rules.unit_class(type_name)
            if t is None:
                continue
            cost = getattr(t, "cost", None) or ()
            wood = cost[1] if len(cost) > 1 else 0
            if wood:
                return wood
        return 0

    def _should_defer_food_building_expansion(self, spend_cost=None):
        """True if a new mill/farm would steal recultivate wood from an age-up.

        Empty farms sitting idle while the AI plants more of them never reach
        the 800-food castle click: each new farm costs the same 60 wood as
        restarting one that is already built.
        """
        spend_cost = spend_cost or ()
        sw = spend_cost[1] if len(spend_cost) > 1 else 0
        res = getattr(self, "resources", None) or ()
        wood = res[1] if len(res) > 1 else 0
        unlock_w = self._next_plan_phase_building_wood_need()
        if unlock_w and wood - sw < unlock_w:
            return True
        if not self._age_up_needs_food():
            return False
        if self._cultivate_missing_wood():
            return True
        farm_w = self._age_up_farm_wood_reserve()
        if not farm_w:
            return False
        return wood - sw < farm_w

    def _has_harvestable_food_buildings(self):
        """True if an owned farm still has food that workers can gather."""
        return self._play_memo_get(
            "harvestable_food", self._has_harvestable_food_buildings_compute
        )

    def _has_harvestable_food_buildings_compute(self):
        for u in getattr(self, "units", ()) or ():
            if not getattr(u, "auto_cultivate", 0):
                continue
            if getattr(u, "resource_qty", 0) > 0:
                return True
        return False

    def _food_engine_running(self):
        """True if the farm network is actually producing food.

        The dark-age wood cap must stay small while the AI has no food
        income at all: with 2/3 of the villagers chopping wood the farms
        starved (jl3).  Once at least one farm is *being harvested* the
        wood reserve can be paid without touching the food engine.

        ``_has_harvestable_food_buildings()`` only asks "is there food in a
        farm"; it is true from the moment the farm is finished, even if no
        villager ever walks to it.  This helper also requires a villager to
        be on the farm, so the cap only relaxes when food really flows.
        """
        has_farm = False
        for u in getattr(self, "units", ()) or ():
            if not getattr(u, "auto_cultivate", 0):
                continue
            has_farm = True
            if getattr(u, "resource_qty", 0) <= 0:
                continue
            for w in getattr(self, "_workers", ()) or ():
                orders = getattr(w, "orders", None) or ()
                if not orders:
                    continue
                o = orders[0]
                if getattr(o, "keyword", None) != "gather":
                    continue
                if getattr(o, "target", None) is u:
                    return True
        if has_farm:
            return False
        # No farm at all: the AI is still building one, so food must come
        # from the wild.  Do not relax the cap either.
        return False

    def _deposit_has_resources(self, target):
        if isinstance(target, Deposit):
            return getattr(target, "qty", 0) > 0
        if hasattr(target, "resource_qty"):
            return target.resource_qty > 0
        return True

    def _wood_memory_square_worth_walking(self, deposit):
        """True if an empty remembered forest is still a useful walk target.

        After castle, chopped piles sit at qty 0. Random auto_explore then
        never returns to those squares (or to still-stocked neighbors).
        """
        if self._deposit_resource_index(deposit) != 1:
            return False
        if not (
            self._wood_below_pending_building()
            and self._later_age_startable_production_wood()
        ):
            return False
        if getattr(deposit, "qty", 0) > 0:
            return True
        return bool(
            getattr(deposit, "resource_regen", 0)
            or getattr(deposit, "qty_max", 0)
        )

    def _gather_target_ok(self, target):
        if target is None or target.place is None:
            return False
        return self._deposit_has_resources(target)

    def _known_ok_deposits(self):
        """Deposits currently worth gathering; shared across workers this play()."""
        return self._play_memo_get("ok_deposits", self._known_ok_deposits_compute)

    def _known_ok_deposits_compute(self):
        result = []
        # Round 8: ``self.perception.union(self.memory)`` allocated a copy of
        # every known entity on every call (2.7k calls / 40min cw1 profile).
        # The result is sorted by a stable key below, so the iteration order
        # does not matter — walk the two sets directly.
        for o in self.perception:
            if isinstance(o, Deposit) and self._gather_target_ok(o):
                result.append(o)
        for o in self.memory:
            if o in self.perception:
                continue
            if isinstance(o, Deposit) and self._gather_target_ok(o):
                result.append(o)
        # 确定性：``perception`` / ``memory`` 是 set，``union`` 的迭代顺序由
        # 对象的 ``id()``（内存地址）决定 —— 跨进程 ASLR 会变。下游
        # ``_choose_gather_target_compute`` 的排序键是
        # (需求比例, 可再生, 距离)，三项都相等时保留输入顺序，于是同一
        # seed 在不同进程里会选到不同的矿点/果园，战斗节奏随之漂移
        # （实测 crazyMod z5 seed 42 跨进程出现 1209.0s / 1045.5s 两种
        # 击杀时间）。
        #
        # 所以这里按稳定的几何 + 名字键排序，让"等距"的矿点有确定次序。
        def _key(o):
            place = getattr(o, "place", None)
            return (
                getattr(place, "x", 0),
                getattr(place, "y", 0),
                getattr(o, "type_name", "") or "",
                getattr(o, "id", 0) or 0,
            )

        result.sort(key=_key)
        return result

    def _huntable_food_deposit_types(self):
        """Deposit type names produced by ``is_huntable`` animals (from rules)."""
        cached = getattr(self, "_cached_huntable_food_deposits", None)
        if cached is not None:
            return cached
        types = set()
        try:
            from soundrts.definitions import rules

            for name in rules.classnames():
                raw = rules.get(name, "is_huntable")
                if raw in (1, "1", True) or (
                    isinstance(raw, list) and raw and str(raw[0]) in ("1", "true", "True")
                ):
                    fd = rules.get(name, "food_deposit")
                    if not fd:
                        continue
                    types.add(fd[0] if isinstance(fd, list) else fd)
        except Exception:
            types = set()
        self._cached_huntable_food_deposits = frozenset(types)
        return self._cached_huntable_food_deposits

    def _worker_can_hunt(self, worker):
        skills = getattr(worker, "basic_skills", None) or getattr(
            worker, "_basic_skills", ()
        )
        if "attack" not in skills:
            return False
        deposits = getattr(worker, "can_gather_deposit", None) or []
        if not deposits:
            return False
        if "all" in deposits:
            return True
        return bool(set(deposits) & self._huntable_food_deposit_types())

    def _worker_can_herd(self, worker):
        if not getattr(worker, "can_herd", 0):
            return False
        skills = getattr(worker, "basic_skills", None) or getattr(
            worker, "_basic_skills", ()
        )
        return "herd" in skills

    def _herded_animals(self, worker):
        result = []
        for p in self.world.players:
            for u in p.units:
                if (
                    getattr(u, "_herd_leader", None) is worker
                    and getattr(u, "hp", 0) > 0
                ):
                    result.append(u)
        return result

    def _world_place_for_unit(self, unit):
        """Map square for pathfinding; None when the unit is inside a container."""
        if getattr(unit, "is_inside", False):
            return None
        place = getattr(unit, "place", None)
        if place is None or not hasattr(place, "shortest_path_distance_to"):
            return None
        return place

    def _world_place_for_pathfinding(self, place):
        """Map square for pathfinding; unwrap container interiors."""
        if getattr(place, "is_inside_place", False):
            place = getattr(place, "outside", None)
        if place is None or not hasattr(place, "shortest_path_distance_to"):
            return None
        return place

    def _herd_dropoff_building(self, worker):
        place = self._world_place_for_unit(worker)
        if place is None:
            return None
        wh = self.nearest_warehouse(place, "resource3", include_building_sites=False)
        if wh is not None and wh.place is not None:
            return wh
        buildings = [
            u
            for u in self.units
            if getattr(u, "is_a_building", False)
            and u.place is not None
            and "resource3" in getattr(u, "storable_resource_types", ())
        ]
        if not buildings:
            return None
        return self._pick_nearest_reachable(place, buildings) or buildings[0]

    def _is_livestock_unit(self, unit):
        """Owned/claimable herd animals (sheep), not wild deer/boar."""
        return bool(
            getattr(unit, "is_huntable", 0)
            and (getattr(unit, "herdable", 0) or getattr(unit, "claimable", 0))
        )

    def _livestock_food_dropoff(self):
        """Town center / mill / pasture that stores food for livestock slaughter."""
        for u in self.units:
            if not getattr(u, "is_a_building", False) or u.place is None:
                continue
            if "resource3" in getattr(u, "storable_resource_types", ()):
                return u
        return None

    def _maintain_owned_livestock(self):
        """Send owned sheep to the food drop-off; workers slaughter them there.

        AoE2 villagers often have ``can_herd 0``: claimed livestock are still
        controllable units, so the AI orders the animals themselves to ``go``.
        """
        dropoff = self._livestock_food_dropoff()
        if dropoff is None or dropoff.place is None:
            return
        dest = dropoff.place
        for animal in self.units:
            if not self._is_livestock_unit(animal):
                continue
            if getattr(animal, "hp", 0) <= 0 or animal.place is None:
                continue
            if getattr(animal, "is_inside", False):
                continue
            if animal.place is dest:
                continue
            orders = getattr(animal, "orders", None) or ()
            if orders:
                o0 = orders[0]
                kw = getattr(o0, "keyword", None)
                if kw == "go" and getattr(o0, "target", None) is dest:
                    continue
                # Explore used to be imperative and would keep sheep wandering.
                if kw == "auto_explore":
                    animal.take_order(["stop"])
            animal.take_order(["go", dest.id], forget_previous=True)

    def _choose_livestock_slaughter_target(self, worker):
        """Owned livestock already at the food drop-off (ready to kill)."""
        if not self._worker_can_hunt(worker):
            return None
        dropoff = self._herd_dropoff_building(worker)
        if dropoff is None or dropoff.place is None:
            dropoff = self._livestock_food_dropoff()
        if dropoff is None or dropoff.place is None:
            return None
        dest = dropoff.place
        origin = self._world_place_for_unit(worker)
        if origin is None:
            return None
        ready = [
            u
            for u in self.units
            if self._is_livestock_unit(u)
            and getattr(u, "hp", 0) > 0
            and u.place is dest
        ]
        if not ready:
            return None
        if worker.place is dest:
            return ready[0]
        return self._pick_nearest_reachable(origin, ready) or ready[0]

    def _choose_claim_livestock_target(self, worker):
        """Neutral claimable sheep: approach with ``go`` to take ownership."""
        origin = self._world_place_for_unit(worker)
        if origin is None:
            return None
        animals = [
            o
            for o in self.perception.union(self.memory)
            if getattr(o, "claimable", 0)
            and getattr(o, "hp", 0) > 0
            and o.place is not None
            and getattr(getattr(o, "player", None), "neutral", False)
        ]
        if not animals:
            return None
        safe = [a for a in animals if not self.square_is_dangerous(a.place)]
        return self._pick_nearest_reachable(origin, safe or animals)

    def _maintain_worker_herding(self, worker):
        """已绑定羊群的工人：引回基地，到基地后宰杀采集。"""
        if getattr(worker, "is_inside", False):
            return False
        herded = self._herded_animals(worker)
        if not herded:
            return False
        dropoff = self._herd_dropoff_building(worker)
        if dropoff is None or dropoff.place is None:
            return False
        if worker.place is dropoff.place:
            for animal in herded:
                if animal.place is worker.place and self._worker_can_hunt(worker):
                    worker.take_order(["attack", animal.id], imperative=True)
                    return True
            return False
        worker.take_order(["go", dropoff.place.id])
        return True

    def _choose_herd_target(self, worker):
        if not self._worker_can_herd(worker):
            return None
        origin = self._world_place_for_unit(worker)
        if origin is None:
            return None
        if self._herded_animals(worker):
            return None
        animals = [
            o
            for o in self.perception.union(self.memory)
            if getattr(o, "herdable", 0)
            and getattr(o, "hp", 0) > 0
            and o.place is not None
            and getattr(o, "_herd_leader", None) is None
            and (
                getattr(getattr(o, "player", None), "neutral", False)
                or o.player is self
            )
        ]
        if not animals:
            return None
        if self._herd_dropoff_building(worker) is None:
            return None
        safe = [a for a in animals if not self.square_is_dangerous(a.place)]
        return self._pick_nearest_reachable(origin, safe)

    def _known_huntable_animals(self):
        """Huntable animals in perception/memory; shared across workers this play()."""

        def _compute():
            result = []
            append = result.append
            # Round 6: Entity declares is_huntable / herdable / claimable /
            # hp / place / player as class-level defaults, so plain attribute
            # loads replace the getattr reflection (10.5M getattr calls /
            # 10min cw1 profile). The except branch keeps the old
            # "missing attribute -> default" behaviour for duck-typed stubs.
            #
            # Round 8: ``self.perception.union(self.memory)`` allocated a
            # fresh set holding every known entity on every play() turn
            # (11.7k times / 40min cw1 profile, 34s tottime).  Iterating
            # the two sets in turn visits the same entities without the
            # copy.  ``union`` also de-duplicated; the memory pass skips
            # entities already seen in perception (the two sets rarely
            # overlap, so the extra check is cheap).
            for o in self.perception:
                try:
                    huntable = o.is_huntable
                    hp = o.hp
                    place = o.place
                    owner = o.player
                    herdable = o.herdable
                    claimable = o.claimable
                except AttributeError:
                    huntable = getattr(o, "is_huntable", 0)
                    hp = getattr(o, "hp", 0)
                    place = getattr(o, "place", None)
                    owner = getattr(o, "player", None)
                    herdable = getattr(o, "herdable", 0)
                    claimable = getattr(o, "claimable", 0)
                if not huntable:
                    continue
                if hp <= 0 or place is None:
                    continue
                if getattr(owner, "neutral", False) or (
                    owner is self and (herdable or claimable)
                ):
                    append(o)
            for o in self.memory:
                if o in self.perception:
                    continue
                try:
                    huntable = o.is_huntable
                    hp = o.hp
                    place = o.place
                    owner = o.player
                    herdable = o.herdable
                    claimable = o.claimable
                except AttributeError:
                    huntable = getattr(o, "is_huntable", 0)
                    hp = getattr(o, "hp", 0)
                    place = getattr(o, "place", None)
                    owner = getattr(o, "player", None)
                    herdable = getattr(o, "herdable", 0)
                    claimable = getattr(o, "claimable", 0)
                if not huntable:
                    continue
                if hp <= 0 or place is None:
                    continue
                if getattr(owner, "neutral", False) or (
                    owner is self and (herdable or claimable)
                ):
                    append(o)
            return result
        return self._play_memo_get("huntable_animals", _compute)

    def _choose_hunt_target(self, worker):
        if not self._worker_can_hunt(worker):
            return None
        origin = self._world_place_for_unit(worker)
        if origin is None:
            return None
        can_herd = self._worker_can_herd(worker)
        dropoff = self._herd_dropoff_building(worker) or self._livestock_food_dropoff()
        drop_place = getattr(dropoff, "place", None) if dropoff is not None else None
        animals = []
        for o in self._known_huntable_animals():
            owner = getattr(o, "player", None)
            # Livestock: never kill in the field. Owned sheep walk to the TC
            # via ``_maintain_owned_livestock``; slaughter only at drop-off.
            # Neutral claimable sheep are approached with ``go`` to claim.
            if self._is_livestock_unit(o):
                if owner is self and drop_place is not None and o.place is drop_place:
                    animals.append(o)
                continue
            if (
                getattr(o, "herdable", 0)
                and can_herd
                and getattr(owner, "neutral", False)
            ):
                continue
            # Wild boar (pursue_attacker): lure to the TC instead of field-killing.
            if self._is_lureable_huntable(o):
                if drop_place is None or o.place is drop_place:
                    animals.append(o)
                continue
            animals.append(o)
        if not animals:
            return None
        # 危险格在挑选时过滤，避免先 A* 全排序再丢弃
        safe = [a for a in animals if not self.square_is_dangerous(a.place)]
        return self._pick_nearest_reachable(origin, safe or animals)

    @staticmethod
    def _rules_flag_on(value):
        if value in (1, True, "1"):
            return True
        if isinstance(value, str) and value.lower() in ("1", "true"):
            return True
        if isinstance(value, (list, tuple)) and value:
            return str(value[0]).lower() in ("1", "true")
        return False

    def _is_lureable_huntable(self, unit):
        """Wild hunt that chase the hitter (AoE2 boar), not sheep/deer."""
        if not getattr(unit, "is_huntable", 0):
            return False
        if getattr(unit, "herdable", 0) or getattr(unit, "claimable", 0):
            return False
        pursue = getattr(unit, "pursue_attacker", None)
        if pursue is None:
            pursue = getattr(type(unit), "pursue_attacker", 0)
        return self._rules_flag_on(pursue)

    def _hunt_lure_dropoff_place(self, worker):
        dropoff = self._herd_dropoff_building(worker)
        if dropoff is None:
            alt = getattr(self, "_livestock_food_dropoff", None)
            if callable(alt):
                dropoff = alt()
        return getattr(dropoff, "place", None) if dropoff is not None else None

    def _worker_gather_order(self, worker):
        """The gather order this worker is really running, or None.

        ``worker.orders[0]`` is not always the meaningful order: an
        *imperative* order (e.g. the boar lure's ``attack``) keeps the head of
        the queue, and the ordinary gather order is pushed behind it.  Every
        "is this worker already gathering?" check used to read only
        ``orders[0]``, so such a worker looked idle and got a *new* gather
        order every single AI turn.  The fresh order can never cancel the
        imperative head (``CreatureOrders.take_order`` keeps ``forget_previous``
        False while an imperative head is queued), so it only lands behind it
        and the next turn sees the same ``attack`` again -- an endless loop.

        Measured on jl3: one villager received 11 gather orders inside a
        single AI turn, alternating farm <-> wood, and never gathered a thing.
        The AI0 food engine measured ~10 food/min because of it.

        This helper looks at the *whole* queue, so a worker that already has a
        live gather order is recognised whatever sits in front of it.
        """
        for o in getattr(worker, "orders", None) or ():
            if getattr(o, "keyword", None) == "gather":
                return o
        return None

    def _worker_gather_resource_index(self, worker):
        """Resource index of the worker's live gather order, or None."""
        o = self._worker_gather_order(worker)
        if o is None:
            return None
        return self._target_resource_index(getattr(o, "target", None))

    def _worker_is_gathering(self, worker):
        """True if the worker has a live gather order (queued behind anything)."""
        return self._worker_gather_order(worker) is not None

    def _worker_order_matches(self, worker, keyword, target=None, target_id=None):
        orders = getattr(worker, "orders", None) or ()
        if not orders:
            return False
        o0 = orders[0]
        if getattr(o0, "keyword", None) != keyword:
            return False
        if target is None and target_id is None:
            return True
        tgt = getattr(o0, "target", None)
        if target is not None and tgt is target:
            return True
        tid = target_id
        if tid is None and target is not None:
            tid = getattr(target, "id", None)
        if tid is not None and (tgt == tid or getattr(tgt, "id", None) == tid):
            return True
        return False

    def _clear_boar_lure(self, worker):
        setattr(worker, "_lure_animal", None)
        setattr(worker, "_lure_run_home", False)

    def _other_lure_workers(self, worker):
        others = []
        pool = list(getattr(self, "_workers", ()) or ())
        if worker is not None and worker not in pool:
            pool.append(worker)
        for u in pool:
            if u is worker:
                continue
            animal = getattr(u, "_lure_animal", None)
            if animal is not None and getattr(animal, "hp", 0) > 0:
                others.append(u)
        return others

    def _choose_boar_lure_target(self, worker):
        if not self._worker_can_hunt(worker):
            return None
        origin = self._world_place_for_unit(worker)
        drop_place = self._hunt_lure_dropoff_place(worker)
        if origin is None or drop_place is None:
            return None
        taken_ids = frozenset(
            id(getattr(u, "_lure_animal", None))
            for u in (getattr(self, "_workers", ()) or ())
            if getattr(u, "_lure_animal", None) is not None
        )

        def _compute():
            animals = []
            for o in self._known_huntable_animals():
                if not self._is_lureable_huntable(o):
                    continue
                if o.place is drop_place:
                    continue
                if id(o) in taken_ids:
                    continue
                animals.append(o)
            if not animals:
                return None
            safe = [a for a in animals if not self.square_is_dangerous(a.place)]
            return self._pick_nearest_reachable(origin, safe or animals)

        return self._play_memo_get(
            ("boar_lure", id(origin), id(drop_place), taken_ids), _compute
        )

    def _choose_lure_kill_target(self, worker):
        """Boar already at the town center / mill: all hunters may finish it."""
        if not self._worker_can_hunt(worker):
            return None
        drop_place = self._hunt_lure_dropoff_place(worker)
        origin = self._world_place_for_unit(worker)
        if drop_place is None or origin is None:
            return None
        ready = [
            o
            for o in self._known_huntable_animals()
            if self._is_lureable_huntable(o) and o.place is drop_place
        ]
        if not ready:
            return None
        if getattr(worker, "place", None) is drop_place:
            return ready[0]
        return self._pick_nearest_reachable(origin, ready) or ready[0]

    def _boar_lure_is_safe(self, worker, animal):
        """True if a villager can lure this animal without dying.

        The AoE2 boar is *faster* than a villager (boar speed 1.5 vs
        villager 0.8) and it pursues whoever hit it (``pursue_attacker 1``).
        A villager that hits the boar and then runs home therefore cannot
        escape: the boar catches it and beats it to death (25 hp vs 2
        damage every 1.5 s).  That is what killed the jl3 AIs: 4 and 5
        villagers died to boars, which kept the food engine from growing
        and the AI never reached its first military wave.

        So only lure an animal that the villager can actually survive:
        it must not be faster than the villager (otherwise the chase is a
        death sentence) and the villager must win the hit trade.

        Data that is missing is treated as "cannot judge" and does not block
        the lure, so the check never disables hunting on its own.
        """
        if animal is None:
            return False
        try:
            animal_speed = int(getattr(animal, "speed", 0) or 0)
            worker_speed = int(getattr(worker, "speed", 0) or 0)
        except (TypeError, ValueError):
            return True
        # A faster pursuer always catches the villager: do not even try.
        if animal_speed > 0 and worker_speed > 0 and animal_speed > worker_speed:
            return False
        try:
            animal_dmg = int(getattr(animal, "mdg", 0) or 0)
            animal_cd = int(getattr(animal, "mdg_cd", 1) or 1)
            worker_dmg = int(getattr(worker, "mdg", 0) or 0)
            worker_cd = int(getattr(worker, "mdg_cd", 1) or 1)
            animal_hp = int(getattr(animal, "hp", 0) or 0)
            worker_hp = int(getattr(worker, "hp", 0) or 0)
        except (TypeError, ValueError):
            return True
        if animal_dmg <= 0 or worker_dmg <= 0:
            return True
        if not animal_hp or not worker_hp:
            return True
        if animal_cd <= 0:
            animal_cd = 1
        if worker_cd <= 0:
            worker_cd = 1
        # How many hits does the villager need to kill the animal, and how
        # many hits does it take before the animal kills the villager?
        hits_to_kill = max(1, -(-animal_hp // worker_dmg))
        hits_to_die = max(1, -(-worker_hp // animal_dmg))
        # The villager wins the trade only if it needs strictly fewer hits.
        return hits_to_kill < hits_to_die

    def _try_start_boar_lure(self, worker):
        if getattr(worker, "_lure_animal", None) is not None:
            return False
        if getattr(worker, "is_inside", False):
            return False
        if self._other_lure_workers(worker):
            return False
        animal = self._choose_boar_lure_target(worker)
        if animal is None:
            return False
        if not self._boar_lure_is_safe(worker, animal):
            return False
        worker._lure_animal = animal
        worker._lure_run_home = False
        worker.take_order(["attack", animal.id], imperative=True)
        return True

    def _maintain_boar_lure(self, worker):
        """Hit the boar once, run to the TC, then kill it when it arrives."""
        animal = getattr(worker, "_lure_animal", None)
        if animal is None:
            return False
        if getattr(animal, "hp", 0) <= 0 or getattr(animal, "place", None) is None:
            self._clear_boar_lure(worker)
            return False
        drop_place = self._hunt_lure_dropoff_place(worker)
        if drop_place is None:
            worker._lure_run_home = False
            if not self._worker_order_matches(worker, "attack", target=animal):
                worker.take_order(["attack", animal.id], imperative=True)
            return True
        if animal.place is drop_place:
            worker._lure_run_home = False
            if not self._worker_order_matches(worker, "attack", target=animal):
                worker.take_order(["attack", animal.id], imperative=True)
            return True
        hit = getattr(animal, "last_attacker", None) is worker
        if hit:
            worker._lure_run_home = True
            if getattr(worker, "place", None) is drop_place:
                if self._worker_order_matches(worker, "attack"):
                    worker.take_order(["stop"])
                return True
            if self._worker_order_matches(
                worker, "go", target=drop_place, target_id=getattr(drop_place, "id", None)
            ):
                return True
            # Imperative attack cannot be replaced by a normal go (would queue
            # behind it). stop is allowed to cancel, then walk home.
            worker.take_order(["stop"])
            worker.take_order(["go", drop_place.id], forget_previous=True)
            return True
        worker._lure_run_home = False
        if not self._worker_order_matches(worker, "attack", target=animal):
            worker.take_order(["attack", animal.id], imperative=True)
        return True

    def _ensure_boar_lure(self):
        """Keep one hunter luring a boar, even if others are already gathering."""
        workers = list(getattr(self, "_workers", ()) or ())
        if not workers:
            return
        if self._other_lure_workers(None):
            return
        if not self._play_memo_get("any_lureable", self._any_lureable_huntable):
            return
        idle = []
        steal = []
        for u in workers:
            if getattr(u, "is_inside", False) or not self._worker_can_hunt(u):
                continue
            if not getattr(u, "orders", None):
                idle.append(u)
                continue
            kw = getattr(u.orders[0], "keyword", None)
            if kw in ("gather", "pickup", "auto_explore"):
                steal.append(u)
        for worker in idle + steal:
            if self._try_start_boar_lure(worker):
                return

    def _any_lureable_huntable(self):
        for o in self._known_huntable_animals():
            if self._is_lureable_huntable(o):
                return True
        return False

    def _gatherable_building_targets(self, worker):
        from .world_extractor import (
            extractor_can_still_yield,
            gather_target_wants_more_workers,
        )

        result = []
        for u in self.units:
            if not getattr(u, "is_a_building", False):
                continue
            if not getattr(u, "resource_type", None):
                continue
            if getattr(u, "is_an_extractor", 0):
                if not extractor_can_still_yield(u):
                    continue
                # SC gas: do not assign a 4th worker while 3 are already on it
                if not gather_target_wants_more_workers(u, worker):
                    continue
            elif getattr(u, "resource_qty", 0) <= 0:
                continue
            if u.place is None or self.square_is_dangerous(u.place):
                continue
            if not Worker._can_gather_target(worker, u):
                continue
            result.append(u)
        return result

    def _item_resource_indices(self, item):
        rewards = getattr(item, "resource_rewards", None) or ()
        indices = []
        for i, amount in enumerate(rewards):
            try:
                if int(amount) > 0:
                    indices.append(i)
            except (TypeError, ValueError):
                continue
        return indices

    def _is_resource_pickup_item(self, obj):
        """Ground loot that grants resources on pickup (e.g. gold_coin from gold_mint)."""
        if obj is None or obj.place is None:
            return False
        # Creature.resource_rewards defaults to [0, 0] (truthy) — only real loot
        # uses default_order "pickup" (Item). Without this, world scans hit every unit.
        if getattr(obj, "default_order", None) != "pickup":
            return False
        rewards = getattr(obj, "resource_rewards", None)
        if not rewards:
            return False
        for amount in rewards:
            try:
                if amount:
                    return True
            except (TypeError, ValueError):
                continue
        return False

    def _collect_resource_pickup_items(self):
        """Scan producers every turn; throttle full perception loot scan."""
        result = []
        seen = set()
        producers = []
        for u in self.units:
            # Entity declares production_item = None as a class default.
            if u.production_item:
                producers.append(u)
        for u in producers:
            place = u.place
            if place is None:
                continue
            for o in place.objects:
                oid = id(o)
                if oid in seen:
                    continue
                if self._is_resource_pickup_item(o):
                    seen.add(oid)
                    result.append(o)
        world = getattr(self, "world", None)
        if world is None:
            return result
        # No resource producers and no prior world-loot cache → skip perception.
        if not producers and not getattr(self, "_pickup_world_scan_cache", None):
            bucket = world.time // 2000
            if getattr(self, "_pickup_world_scan_bucket", -1) == bucket:
                return result
        # World loot in perception — at most every 2s game time
        bucket = world.time // 2000
        if getattr(self, "_pickup_world_scan_bucket", -1) != bucket:
            self._pickup_world_scan_bucket = bucket
            cached = []
            for o in self.perception:
                # Cheap prefilter (Creature defaults fooled bare rewards check)
                if getattr(o, "default_order", None) != "pickup":
                    continue
                oid = id(o)
                if oid in seen:
                    continue
                if self._is_resource_pickup_item(o):
                    seen.add(oid)
                    result.append(o)
                    cached.append(o)
            self._pickup_world_scan_cache = cached
        else:
            for o in getattr(self, "_pickup_world_scan_cache", ()):
                if o.place is None:
                    continue
                oid = id(o)
                if oid in seen:
                    continue
                if self._is_resource_pickup_item(o):
                    seen.add(oid)
                    result.append(o)
        return result

    def _resource_pickup_items_cached(self):
        """Per world-time cache: pickup scans were ~9M calls / 10min bench."""
        t = getattr(getattr(self, "world", None), "time", -1)
        if getattr(self, "_pickup_cache_time", None) == t:
            return self._pickup_cache_list
        items = self._collect_resource_pickup_items()
        self._pickup_cache_time = t
        self._pickup_cache_list = items
        return items

    def _iter_resource_pickup_items(self):
        return iter(self._resource_pickup_items_cached())

    def _item_need_ratio(self, item):
        idxs = self._item_resource_indices(item)
        if not idxs:
            return 999.0
        return min(self._resource_need_ratio(i) for i in idxs)

    def _worker_can_pickup(self, worker):
        if getattr(worker, "is_inside", False):
            return False
        if not getattr(worker, "have_inventory_space", False):
            return False
        skills = getattr(worker, "basic_skills", None) or getattr(
            worker, "_basic_skills", ()
        )
        return "pickup" in skills

    def _choose_pickup_target(self, worker, resource_indices=None):
        if not self._worker_can_pickup(worker):
            return None
        origin = self._world_place_for_unit(worker)
        if origin is None:
            return None
        items = self._resource_pickup_items_cached()
        if not items:
            return None
        candidates = []
        for item in items:
            if self.square_is_dangerous(item.place):
                continue
            idxs = self._item_resource_indices(item)
            if resource_indices is not None and not any(
                i in resource_indices for i in idxs
            ):
                continue
            candidates.append(item)
        if not candidates:
            return None
        candidates.sort(
            key=lambda t: (
                self._item_need_ratio(t),
                square_of_distance(origin.x, origin.y, t.place.x, t.place.y),
            )
        )
        best = self._item_need_ratio(candidates[0])
        preferred = [
            t for t in candidates if self._item_need_ratio(t) <= best + 1e-9
        ]
        return self._pick_nearest_reachable(
            origin, preferred
        ) or self._pick_nearest_reachable(origin, candidates)

    def _maintain_resource_pickups(self, max_workers=2):
        """Send workers to pick up free resource loot (gold_mint coins, chests, …)."""
        items = self._resource_pickup_items_cached()
        if not items:
            return
        already = sum(
            1
            for u in self._workers
            if u.orders and u.orders[0].keyword == "pickup"
        )
        need = max_workers - already
        if need <= 0:
            return
        for u in self._workers:
            if need <= 0:
                break
            if u.orders and u.orders[0].keyword in ("build", "repair", "pickup"):
                continue
            target = self._choose_pickup_target(u)
            if target is None:
                continue
            if u.orders and u.orders[0].keyword in (
                "auto_explore",
                "auto_attack",
                "gather",
            ):
                u.take_order(["stop"])
            u.take_order(["pickup", target.id])
            need -= 1

    def _choose_gather_target(self, worker, resource_indices=None):
        """Pick a gather target, preferring the most needed resource type.

        When food (or another resource) is low, owned gatherable buildings such as
        farms are considered alongside deposits so peasants actually harvest them.
        """
        origin = self._world_place_for_unit(worker)
        if origin is None:
            return None
        allowed = getattr(worker, "can_gather_deposit", None) or ()
        try:
            allowed_key = tuple(allowed)
        except TypeError:
            allowed_key = ("all",)
        idx_key = tuple(resource_indices) if resource_indices is not None else None
        # 缓存键必须区分**工人**，不能只按起点方格。
        #
        # 原来的键是 (起点方格 id, 资源过滤, 可采集类型, 飞行/地面)，
        # 于是站在同一格上的所有工人拿到**同一个**目标 —— 这才是
        # "所有人挤在一个农场"的真正原因（光改排序键没用）。
        #
        # 现在把工人自己的 id 放进键里：每个工人单独算一次目标，
        # 于是第 2 个工人能看到"那边已经有人了"，从而散开。
        #
        # 昂贵的"候选扫描"仍然共享（见 ``_gather_candidates``），所以
        # 每个工人多付的只是一次**挑选**，不是一次**扫描**。
        worker_id = getattr(worker, "id", None)
        if worker_id is None:
            worker_id = id(worker)
        return self._play_memo_get(
            (
                "gather_tgt",
                worker_id,
                getattr(origin, "id", None),
                idx_key,
                allowed_key,
                getattr(worker, "airground_type", "ground"),
            ),
            lambda: self._choose_gather_target_compute(
                worker, origin, resource_indices
            ),
        )

    def _gather_candidates(self, worker, resource_indices=None):
        """The gather targets this worker may choose from.

        The scan is shared between the workers of one play() turn: it
        only depends on what the worker may gather and on the resource
        filter, not on which worker is asking.  Only the final *pick*
        is per-worker, so spreading the workers costs one cheap pick
        each instead of one full scan each.
        """
        allowed = getattr(worker, "can_gather_deposit", None) or ()
        try:
            allowed_key = tuple(allowed)
        except TypeError:
            allowed_key = ("all",)
        idx_key = tuple(resource_indices) if resource_indices is not None else None

        def _compute():
            candidates = []
            for o in self._known_ok_deposits():
                if not self._worker_can_gather_deposit(worker, o):
                    continue
                if not Worker._gather_terrain_ok_for_unit(worker, o):
                    continue
                idx = self._target_resource_index(o)
                if resource_indices is not None and idx not in resource_indices:
                    continue
                candidates.append(o)

            for u in self._gatherable_building_targets(worker):
                idx = self._target_resource_index(u)
                if resource_indices is not None and idx not in resource_indices:
                    continue
                candidates.append(u)
            return candidates

        return self._play_memo_get(
            (
                "gather_cands",
                allowed_key,
                idx_key,
                getattr(worker, "airground_type", "ground"),
            ),
            _compute,
        )

    def _choose_gather_target_compute(self, worker, origin, resource_indices=None):
        candidates = self._gather_candidates(worker, resource_indices)

        # Honor per-point AI crew caps before need/distance sorting: a WC3
        # gold mine takes at most gather_max_workers (5) assigned workers and
        # a legacy slot-only point (SC gas) takes at most gather_slots.
        # Workers beyond the cap fall through to the next resource (lumber)
        # instead of queueing uselessly at a saturated mine. Manual orders
        # are unaffected (they bypass AI assignment entirely).
        if candidates:
            try:
                from .world_extractor import (
                    assigned_counts_by_target,
                    gather_target_wants_more_workers,
                )

                # One pass over all units for every candidate, instead of
                # one full scan per candidate (the old listcomp was
                # O(candidates x all units) and dominated late-game
                # re-picks when deposits deplete).  Counts match
                # count_workers_assigned_to_gather_target(t, exclude=worker)
                # exactly: identity match on order.target, worker excluded.
                _world = getattr(self, "world", None)
                if _world is not None and not hasattr(_world, "players"):
                    _world = None
                _counts = assigned_counts_by_target(
                    candidates, world=_world, exclude=worker
                )
                capped = [
                    t
                    for t in candidates
                    if gather_target_wants_more_workers(
                        t, worker, assigned=_counts.get(id(t), 0)
                    )
                ]
                if capped:
                    candidates = capped
                elif capped is not None and len(capped) == 0:
                    # Every known point is at its crew cap; stay idle this
                    # turn (the crew already mining keeps the economy moving)
                    # rather than piling a 6th worker onto a saturated mine.
                    return None
            except Exception:
                pass

        if candidates:
            # AoE2 food comes from two very different places: the AI's own
            # *farm* (renewable — replanted for 60 wood, yields 175 food over
            # and over) and a wild *orchard* / deer / sheep (finite, it runs
            # out).  Sorting purely by need ratio and then by distance sent
            # every villager to the closest wild orchard, so the farm stood
            # untouched at 175 food while the AI starved at ~300 food and
            # never reached the 500-food feudal click (jl3).
            #
            # So a renewable food building wins the tie against a wild
            # deposit of the same resource.
            def _renewable_rank(t):
                idx = self._target_resource_index(t)
                if idx != 2:
                    return 1
                if getattr(t, "auto_cultivate", 0) and getattr(t, "resource_qty", 0) > 0:
                    return 0
                return 1

            # 采集负载均衡：同样"需要"的候选里，去**人少**的那个。
            #
            # 原来的排序键是 (需求比例, 可再生, 距离)，于是第 2 个、
            # 第 3 个工人会得到和第 1 个工人一样的答案 —— 所有人挤到
            # 最近的那个农场/果园上，第二好的食物源一直空着。
            #
            # 注意：``_pick_nearest_reachable`` 内部会**按距离重排**，
            # 所以光改排序键是不够的 —— 那样做等于没做。真正起作用的
            # 是在**选择层**先按"已分配人数"分桶：取人数最少的那一桶
            # 里的候选，再在里面挑最近的（见下面的 _load 分桶）。
            #
            # 人数用 world_extractor 的通用计数接口，模组无关。
            #
            # 难度分级：beginner/timers 故意让工人挤在一起（新手 AI
            # 分散开只是更难打，初级难度的意义就是好打）；其余难度
            # 才做均衡。分级表在 world_ai_economy 里。
            _ai_type = getattr(self, "AI_type", None)
            _balancing = _ai_economy.balances_workers(_ai_type)
            _strict = _ai_economy.balances_strictly(_ai_type)

            def _sort_key(t):
                idx = self._target_resource_index(t)
                need = self._resource_need_ratio(idx)
                renew = _renewable_rank(t)
                dist = square_of_distance(origin.x, origin.y, t.place.x, t.place.y)
                return (need, renew, dist)

            candidates.sort(key=_sort_key)
            best_ratio = self._resource_need_ratio(
                self._target_resource_index(candidates[0])
            )
            # 均衡的候选集合：
            # * 严格分级（advanced 及以上）：只把"同样需要"的候选一起
            #   考虑 —— 工人散开，但不跑到不需要的资源上去。
            # * 宽松分级（intermediate 等）：把该资源的**所有**候选都
            #   纳入，于是工人会散到每一个食物源（包括那个次优的果园）。
            if _strict:
                need_limit = best_ratio + 1e-9
            else:
                best_idx = self._target_resource_index(candidates[0])
                need_limit = max(
                    self._resource_need_ratio(
                        self._target_resource_index(t)
                    )
                    for t in candidates
                    if self._target_resource_index(t) == best_idx
                ) + 1e-9
            preferred = [
                t
                for t in candidates
                if self._resource_need_ratio(self._target_resource_index(t))
                <= need_limit
            ]
            # The renewable preference has to be applied at the *selection*
            # level, not merely in the sort order: ``_pick_nearest_reachable``
            # re-sorts by distance, so a farm that is farther than the wild
            # orchard was always skipped and the farm stood at 0 food
            # forever (jl3: 4 farms built, all with resource_qty 0, while the
            # AI starved below the 500-food feudal click).
            #
            # So when food is the resource we want and at least one renewable
            # food building is available, restrict the candidate set to the
            # renewable ones.
            if self._target_resource_index(candidates[0]) == 2:
                renewable = [t for t in preferred if _renewable_rank(t) == 0]
                if renewable:
                    preferred = renewable
            avoid = True

            def _gather_place(t):
                return Worker.gather_stand_place(worker, t) or getattr(t, "place", None)

            # 负载均衡必须在**选择层**做：``_pick_nearest_reachable``
            # 内部按欧氏距离重排候选，所以如果只是把"已分配人数"塞进
            # 排序键，到了这里又会被距离覆盖掉，等于没做。
            #
            # 做法：按"已分配人数"给候选分桶，取**人数最少**的那一桶
            # 作为首选集合；桶里再按距离挑最近的。这样第一个工人去
            # 最近的那个源，第二个工人发现那边已经有人了，就去下一个
            # 源 —— 工人依次散开，而且每个源都不会被塞爆。
            #
            # 只有一桶的时候行为和以前完全一样（新手难度就是这一桶）。
            if _balancing and len(preferred) > 1:
                loads = _ai_economy.worker_loads(preferred, world=self.world)
                values = [loads.get(t, 0) for t in preferred]
                min_load = min(values)
                if min_load < max(values):
                    least_loaded = [
                        t for t in preferred if loads.get(t, 0) == min_load
                    ]
                    # Balancing must not send a worker across the map just
                    # because a far deposit is empty (WC3 b2: a peasant was
                    # sent 3 bridges north to an empty mine while the home
                    # mine stood beside the town hall, halving gold income
                    # and stalling `get 6 peasant ...` on line 1).  Only
                    # spread to sources on the worker's own or an adjacent
                    # square; if the least-loaded bucket is all far away,
                    # keep the full preferred set and let distance pick.
                    try:
                        # id() set, not the objects themselves: some place
                        # objects (e.g. SimpleNamespace stubs) are unhashable,
                        # and a set literal over them would raise here and
                        # silently disable balancing via the except below.
                        near_ids = {id(origin)}
                        has_adjacency = False
                        for _attr in ("neighbors", "strict_neighbors"):
                            _ns = getattr(origin, _attr, None)
                            if _ns:
                                has_adjacency = True
                            for _n in _ns or ():
                                near_ids.add(id(_n))
                        if not has_adjacency:
                            # No adjacency info on this square object (stub /
                            # synthetic places): the distance guard cannot be
                            # evaluated, so keep the plain least-loaded bucket
                            # instead of silently disabling balancing.
                            preferred = least_loaded
                        else:
                            near_least = [
                                t
                                for t in least_loaded
                                if id(_gather_place(t)) in near_ids
                            ]
                            if near_least:
                                preferred = near_least
                    except Exception:
                        pass

            pick_from = origin
            if (
                self._keep_lumberjacks()
                and preferred
                and self._target_resource_index(preferred[0]) == 1
            ):
                home = self._wood_dropoff_place()
                if home is not None:
                    pick_from = home
            picked = self._pick_nearest_reachable(
                pick_from, preferred, avoid=avoid, scan_rest=False, top_k=4,
                place_of=_gather_place,
            )
            if picked is not None:
                return picked
            if len(preferred) < len(candidates):
                picked = self._pick_nearest_reachable(
                    pick_from, candidates, avoid=avoid, scan_rest=False, top_k=4,
                    place_of=_gather_place,
                )
                if picked is not None:
                    return picked
            # Workshop wood after castle: do not skip the last trees because a
            # neighboring square was once flagged dangerous. Watchdog lines hide
            # workshop from ``_has_startable_plan_production_building``.
            if self._need_later_age_production_wood():
                wood_only = [
                    t
                    for t in candidates
                    if self._target_resource_index(t) == 1
                ]
                if wood_only:
                    picked = self._pick_nearest_reachable(
                        origin, wood_only, avoid=False, scan_rest=False, top_k=4,
                        place_of=_gather_place,
                    )
                    if picked is not None:
                        return picked
            # Path blocked: keep the Euclidean-nearest known deposit instead of
            # rescanning perception via choose(Deposit) (that listcomp was ~21s
            # of Computer.play on cw1 15-beginner).
            return preferred[0] if preferred else candidates[0]

        return None

    def _send_worker_toward_known_wood(self, worker):
        """Walk toward a remembered wood pile when gather targeting cannot path yet."""
        origin = self._world_place_for_unit(worker)
        dest = None
        best = None
        same_square = None
        for o in self.perception.union(getattr(self, "memory", ()) or ()):
            if not isinstance(o, Deposit):
                continue
            if self._deposit_resource_index(o) != 1:
                continue
            gatherable = self._gather_target_ok(o)
            if not gatherable and not self._wood_memory_square_worth_walking(o):
                continue
            place = getattr(o, "place", None)
            if place is None or getattr(place, "id", None) is None:
                continue
            if origin is not None and (
                place is origin
                or getattr(place, "id", None) == getattr(origin, "id", None)
            ):
                if same_square is None and (
                    gatherable or self._wood_memory_square_worth_walking(o)
                ):
                    same_square = o
                continue
            try:
                if (
                    not self._need_later_age_production_wood()
                    and self.square_is_dangerous(place)
                ):
                    continue
            except Exception:
                pass
            if origin is not None:
                try:
                    dist = square_of_distance(origin.x, origin.y, place.x, place.y)
                except Exception:
                    dist = 0
            else:
                dist = 0
            if best is None or dist < best:
                best = dist
                dest = place
        # Chop the square we already stand on (including qty-0 regen after
        # castle) before walking to another remembered forest.
        if same_square is not None and (
            dest is None or self._gather_target_ok(same_square)
        ):
            orders = getattr(worker, "orders", None) or ()
            kw = getattr(orders[0], "keyword", None) if orders else None
            tgt = getattr(orders[0], "target", None) if orders else None
            if kw == "gather" and (
                tgt is same_square
                or getattr(tgt, "id", None) == getattr(same_square, "id", None)
            ):
                return True
            if kw in ("auto_explore", "auto_attack", "go", "gather"):
                worker.take_order(["stop"])
            worker.take_order(["gather", same_square.id])
            return True
        if dest is None:
            # Never seen a tree (jl3 off-spawn woods): walk into a neighbor so
            # piles enter LOS. Empty remembered piles must still explore —
            # bouncing on one neighbor never finds a new forest.
            seen_wood = False
            for o in self.perception.union(getattr(self, "memory", ()) or ()):
                if isinstance(o, Deposit) and self._deposit_resource_index(o) == 1:
                    seen_wood = True
                    break
            if not seen_wood and self._send_worker_to_adjacent_square(worker):
                return True
            return self._send_worker_to_scout_for_wood(worker)
        orders = getattr(worker, "orders", None) or ()
        if orders and getattr(orders[0], "keyword", None) == "go":
            tgt = getattr(orders[0], "target", None)
            if tgt is dest or getattr(tgt, "id", None) == dest.id:
                return True
        if orders and getattr(orders[0], "keyword", None) in (
            "auto_explore",
            "auto_attack",
            "gather",
        ):
            worker.take_order(["stop"])
        worker.take_order(["go", dest.id])
        return True

    def _count_wood_scouts(self):
        n = 0
        for u in getattr(self, "_workers", ()) or ():
            orders = getattr(u, "orders", None) or ()
            if orders and getattr(orders[0], "keyword", None) == "auto_explore":
                n += 1
        return n

    def _wood_scout_worker_cap(self):
        """How many villagers may explore for wood.

        Cap of 2 while a later expensive age is still unpaid or researching:
        sending the town walking empties farms and walks into fights. After
        that age, workshop wood (including watchdog lines that hide the
        building from the current get) may take the lumberjack cap.
        """
        if not self._need_later_age_production_wood():
            return 2
        n_w = max(1, len(getattr(self, "_workers", ()) or ()))
        return self._wood_gather_worker_cap(n_w)

    def _send_worker_to_scout_for_wood(self, worker):
        """Explore when remembered wood piles are empty so recultivate can restart."""
        orders = getattr(worker, "orders", None) or ()
        kw = getattr(orders[0], "keyword", None) if orders else None
        if kw == "auto_explore":
            return True
        if kw in ("build", "repair"):
            return False
        if self._worker_is_carrying(worker) or self._worker_is_returning_home(worker):
            return False
        # Keep lumberjacks and walks toward known piles. Farm/gold gatherers
        # may scout only after a later age unlocks a production building
        # (workshop). Doing this in feudal empties farms and walks into fights.
        if kw == "gather":
            tgt = getattr(orders[0], "target", None)
            if self._target_resource_index(tgt) == 1:
                return False
            if not self._later_age_startable_production_wood():
                return False
        elif kw in ("go", "pickup"):
            return False
        if self._count_wood_scouts() >= self._wood_scout_worker_cap():
            return False
        if kw in ("auto_attack", "gather"):
            worker.take_order(["stop"])
        worker.take_order(["auto_explore"])
        return True

    def _send_worker_to_adjacent_square(self, worker):
        """Walk a peasant into a neighboring square so off-spawn woods enter LOS."""
        origin = self._world_place_for_unit(worker)
        if origin is None:
            return False
        neighbors = [
            n
            for n in (getattr(origin, "neighbors", ()) or ())
            if n is not None and getattr(n, "id", None) is not None
        ]
        neighbors.sort(key=lambda n: n.id)
        if not neighbors:
            return False
        orders = getattr(worker, "orders", None) or ()
        kw = getattr(orders[0], "keyword", None) if orders else None
        if kw == "go":
            return True
        if self._worker_is_carrying(worker) or self._worker_is_returning_home(worker):
            return False
        if kw == "auto_explore" and not self._need_later_age_production_wood():
            return True
        dest = neighbors[0]
        try:
            safe = [
                n
                for n in neighbors
                if not self.square_is_dangerous(n)
            ]
            if safe:
                dest = safe[0]
        except Exception:
            pass
        if orders and getattr(orders[0], "keyword", None) in (
            "auto_explore",
            "auto_attack",
            "gather",
        ):
            worker.take_order(["stop"])
        worker.take_order(["go", dest.id])
        return True

    def _is_dedicated_scout(self, u):
        """True if *u* is the unit currently doing map exploration.

        The scout is the only unit the AI keeps on ``auto_explore``, and the
        economy must not steal it.  On res jl1 the single starting peasant
        was exploring the map (destination square 6 = the human base) when
        the wood/gather pass took it back to chop trees: the AI then had no
        scout at all for two and a half minutes, and the first sighting of
        the enemy base happened at 3m32s (3m24s on some seeds) instead of the
        ~30s the walk itself takes.  Because the scout was only re-tasked on
        some seeds, the discovery time jittered by 8.4s.
        """
        return bool(getattr(u, "_is_scout", False))

    def _send_workers_toward_resources(self, resource_indices, max_workers=None):
        """Reassign a few workers to gather specifically needed resources (e.g. farm food)."""
        if not resource_indices:
            return
        indices = list(resource_indices)
        n_w = max(1, len(getattr(self, "_workers", ()) or ()))

        def _cap_for(resource_index):
            if resource_index == 1:
                return self._wood_gather_worker_cap(n_w)
            if resource_index == 2:
                # Food for the age-up is the whole point of the dark age: the
                # 500-food feudal click gates the first military wave.  The
                # cap used to be tied to ``_keep_lumberjacks()``, so as soon as
                # the AI reserved wood for the barracks (175) the food cap
                # collapsed to 2 villagers and the feudal click slipped past
                # 20 minutes (jl3).  Lumberjacks are protected by the
                # ``_keep_lumberjacks()`` guard in the loop below, so the food
                # cap can be generous without stealing them.
                if self._age_up_needs_food():
                    return max(3, n_w // 2)
                # Blocked on the food-costing age: the 500-food bank needs
                # every villager the farm can feed, and the wild orchard is
                # finite (it runs out after the first harvests).
                if self._saving_food_for_age():
                    return max(4, (n_w * 2) // 3)
                return 2
            if resource_index == 0:
                # Gold for the get line's soldiers (militia 20, aoe_archer 45).
                # 4 militia + 8 aoe_archer = 440 gold; with the default cap of
                # 2 miners the wave could never be paid for.
                gold_need = self._plan_unit_gold_need()
                res = getattr(self, "resources", None) or ()
                gold = res[0] if len(res) > 0 else 0
                if gold_need and gold < gold_need:
                    # At least half the workforce on gold while soldiers
                    # are unaffordable: n_w//4 capped WC3 b2 at 2 miners
                    # with 7-9 workers, so a 135-200 gold footman/grunt
                    # took forever while 5 workers chopped surplus wood.
                    return max(2, n_w // 2)
                if (
                    "resource1" in self._age_up_missing_resource_types()
                    and not self._keep_lumberjacks()
                ):
                    return max(2, n_w // 3)
            return 2

        caps = {}
        for resource_index in indices:
            cap = max_workers
            if cap is None:
                cap = _cap_for(resource_index)
            caps[resource_index] = cap

        # The cap table must cover *every* resource, not only the ones this
        # pass asks for.        #
        # The dark-age get line asks for food (500) and wood (175) in the
        # *same* turn, and ``Computer.gather()`` sends one request per
        # missing resource.  The two passes ran back to back over the same
        # worker list: the wood pass put two villagers on the trees, and the
        # food pass -- whose ``caps`` only knew about food -- saw them on
        # wood, found "wood is under its cap" nowhere and took them back
        # onto the farms.  The next turn repeated the whole dance.
        #
        # Every re-issue re-created the ``GatherOrder``, which resets the
        # continuous-gather accumulator (``_cont_accum`` / ``_cont_last_t``)
        # and throws away the cargo in transit, so neither wood nor food ever
        # accumulated: the 500-food feudal click slipped past 24 minutes and
        # the AI never attacked (jl3: 3 intermediate AIs silent for 30+ min).
        all_caps = dict(caps)
        for resource_index in (0, 1, 2):
            if resource_index not in all_caps:
                all_caps[resource_index] = _cap_for(resource_index)

        def _gather_resource_index(u):
            # Look at the WHOLE order queue, not just orders[0]: an imperative
            # order (boar lure's "attack") keeps the head of the queue and
            # hides the live gather order behind it.  Reading only orders[0]
            # made such workers look idle, so the AI re-issued a gather order
            # every turn (11 times in one turn on jl3) and the worker never
            # gathered anything.
            return self._worker_gather_resource_index(u)

        def _is_already_gathering(u, target):
            """True if *u* already has a live gather order for *target*.

            Re-issuing a gather order for the *same* target is pure waste: it
            cancels the running ``GatherOrder`` and installs a fresh one, which
            resets the continuous-gather accumulator (``_cont_accum`` /
            ``_cont_last_t``) and throws the cargo in transit away.
            """
            orders = getattr(u, "orders", None) or ()
            for o in orders:
                if getattr(o, "keyword", None) != "gather":
                    continue
                if getattr(o, "target", None) is target:
                    return True
            return False

        # The counts must cover every resource too: the guard below compares
        # the *current* worker count of a resource against that resource's
        # cap, so a resource that is not in this pass would look like "no
        # workers at all" and its workers would be stolen.
        #
        # Counting the same workers twice would double every count, so a
        # resource that was already at its cap would look like it had twice
        # as many workers as it did -- and the guard would then let the food
        # pass steal the lumberjacks (and vice versa).
        counts = {i: 0 for i in all_caps}
        for u in getattr(self, "_workers", ()) or ():
            idx = _gather_resource_index(u)
            if idx is not None and idx in counts:
                counts[idx] += 1

        for resource_index in indices:
            cap = caps[resource_index]
            # A crew that is already at (or above) its cap needs nobody.
            #
            # This check used to depend on the ORDER in which the workers
            # happen to sit in ``self._workers``: the pass walked the list
            # and, as soon as it met a worker of *another* resource, stole
            # it -- even when this resource's own crew was already full
            # (that crew was only counted further down the list).  The food
            # pass and the wood pass then stole from each other on every
            # single AI tick: 4-6 ``stop``+``gather`` pairs per turn, each
            # pair cancelling the running GatherOrder, which resets the
            # continuous-gather accumulator and throws the cargo in transit
            # away.  The food engine then produced ~40 food/min instead of
            # ~100, and the 500-food feudal click slipped past 17 minutes
            # (jl3).
            #
            # So the crew size is checked up-front, against the *global*
            # counts, and the pass is skipped when the crew is full.
            if counts.get(resource_index, 0) >= cap:
                continue
            sent = 0
            for u in self._workers:
                if sent >= cap:
                    break
                if getattr(u, "is_inside", False):
                    continue
                # The dedicated scout is on the map looking for the enemy:
                # pulling it onto a farm or a tree hides the AI for minutes.
                if self._is_dedicated_scout(u):
                    continue
                if u.orders and u.orders[0].keyword in ("build", "repair"):
                    continue
                if u.orders and u.orders[0].keyword == "pickup":
                    current = u.orders[0].target
                    if resource_index in self._item_resource_indices(current):
                        sent += 1
                        continue
                # The live gather order may sit BEHIND an imperative head
                # (boar lure "attack"), so look through the whole queue.
                gather_order = self._worker_gather_order(u)
                if gather_order is not None:
                    current = getattr(gather_order, "target", None)
                    current_idx = self._target_resource_index(current)
                    if current_idx == resource_index:
                        if (
                            resource_index == 1
                            and self._wood_almost_covers_plan_building()
                        ):
                            mode = getattr(gather_order, "mode", None)
                            if mode not in ("bring_back", "store"):
                                better = self._choose_gather_target(
                                    u, resource_indices=[1]
                                )
                                home = self._wood_dropoff_place()
                                cur_place = getattr(current, "place", None)
                                bet_place = (
                                    getattr(better, "place", None)
                                    if better is not None
                                    else None
                                )
                                if (
                                    better is not None
                                    and better is not current
                                    and home is not None
                                    and cur_place is not None
                                    and bet_place is not None
                                    and square_of_distance(
                                        home.x, home.y, bet_place.x, bet_place.y
                                    )
                                    + 1
                                    < square_of_distance(
                                        home.x, home.y, cur_place.x, cur_place.y
                                    )
                                ):
                                    u.take_order(["stop"])
                                    u.take_order(["gather", better.id])
                        sent += 1
                        continue
                    # Feudal needs gold AND wood: sequential passes used to
                    # stop miners then lumberjacks every AI turn, so trips
                    # never finished (jl1 beginner idle).
                    #
                    # The cap table must cover *every* resource, not only the
                    # ones this pass asks for, otherwise the wood pass and
                    # the food pass steal each other's workers every turn
                    # (jl3: the 500-food feudal click slipped past 24 min).
                    #
                    # A worker whose resource is *reserved* (food while an
                    # age-up is banked, wood while a building is unpaid) is
                    # never re-tasked, whatever the cap says.  A worker whose
                    # resource is merely *under its cap* may be re-tasked when
                    # that resource is not reserved: gold is only needed for
                    # the get line's soldiers, so a miner standing on an idle
                    # mine is pure waste (jl1: the beginner AI had 500 gold,
                    # 80 wood and no food, and the gold miner was never moved
                    # onto the farm).
                    if current_idx != resource_index:
                        # Cap-based protection: a worker whose resource crew is
                        # at (or below) its cap is doing its job and must not
                        # be re-tasked.  Re-tasking resets the continuous
                        # gather accumulator and throws the cargo away, so the
                        # income collapses.
                        #
                        # This used to be exactly what the code did.  It was
                        # replaced by a pure "is this resource reserved?"
                        # test, which dropped the cap protection: on res jl1
                        # the gold pass and the wood pass stole each other's
                        # workers every single turn (727 AI orders in 60
                        # seconds), nothing was ever gathered, and the
                        # beginner AI stayed at 0 food and never clicked
                        # feudal.
                        at_cap = (
                            counts.get(current_idx, 0)
                            <= all_caps.get(current_idx, 0)
                        )
                        if current_idx == 0:
                            # Gold is only needed for the get-line soldiers
                            # and for the age-up click.  A miner standing on
                            # an idle mine is pure waste, so this is the one
                            # worker that may be moved onto a farm (jl1: the
                            # beginner AI had 500 gold, 80 wood and no food,
                            # and the gold miner was never moved).
                            reserved = at_cap and self._gold_is_needed()
                        elif current_idx == 1:
                            # Wood: keep the crew up to its cap.  Above the
                            # cap the surplus chopper goes back to food --
                            # the dark-age barracks reserve (175 wood) used
                            # to pin 5-8 villagers to the trees for the whole
                            # game and the food engine produced ~20/min on
                            # jl3.
                            #
                            # The cap alone must NOT protect the chopper
                            # against the *gold* pass: a crew that sits
                            # exactly at its cap while the wood stockpile
                            # already covers every pending wood commitment
                            # is pure waste, and the gold pass could not
                            # free it.  On res jl1 the choppers stood at
                            # exactly 3 (= the cap) for nine and a half
                            # minutes: every one of them was "reserved", so
                            # the gold pass skipped all of them and *no*
                            # villager ever mined gold -- the barracks was
                            # never paid and the AI never attacked.
                            #
                            # The food pass keeps the old, strict rule: food
                            # gates the 500-food feudal click, so a
                            # lumberjack must never be pulled onto a farm
                            # while the wood is still short (jl3 ping-pong
                            # regression).
                            if resource_index == 0:
                                reserved = at_cap and self._wood_crew_is_needed()
                            else:
                                reserved = at_cap
                        else:
                            # Food gates the 500-food feudal click, so a
                            # farmer is never worth more as a lumberjack --
                            # but only up to the food cap.  Beyond the cap
                            # the surplus farmers are idle anyway: the single
                            # farm holds 175 food and the whole crew cannot
                            # eat it, so they are the natural source of the
                            # wood the farm needs to be replanted.
                            #
                            # Protecting *every* farmer unconditionally was
                            # the jl3 deadlock: 6-7 farmers stood on one farm
                            # that was already empty, no lumberjack was ever
                            # sent to the trees, the 60-wood replant never
                            # came and the food bank stayed at ~400.
                            reserved = at_cap and self._resource_is_reserved(
                                current_idx
                            )
                        if reserved:
                            continue
                    # Keep miners on gold while a later expensive age still needs it.
                    if (
                        resource_index == 2
                        and current_idx == 0
                        and "resource1" in self._age_up_missing_resource_types()
                    ):
                        continue
                # gold_mint coins etc. before mines when that resource is missing
                old_idx = _gather_resource_index(u)
                # A worker that already carries cargo must finish its trip:
                # stopping it throws the load away and the income collapses.
                if self._worker_is_carrying(u) or self._worker_is_returning_home(u):
                    # A worker that already carries cargo must finish its trip:
                    # stopping it throws the load away and the income collapses.
                    #
                    # It must also NOT be counted as a worker of the resource
                    # this pass asks for.  It is still gathering its *old*
                    # resource, so it neither frees a slot in its own crew
                    # nor fills a slot in the requested one.  Counting it in
                    # the requested crew exhausted that crew's quota without
                    # assigning anybody (the food pass "used up" the wood
                    # quota with a wood-carrying farmer, so nobody was ever
                    # sent to the farm).
                    continue
                pickup = self._choose_pickup_target(
                    u, resource_indices=[resource_index]
                )
                if pickup is not None:
                    if u.orders and u.orders[0].keyword in (
                        "auto_explore",
                        "auto_attack",
                        "gather",
                    ):
                        u.take_order(["stop"])
                    u.take_order(["pickup", pickup.id])
                    if old_idx in counts:
                        counts[old_idx] = max(0, counts[old_idx] - 1)
                    if resource_index in counts:
                        counts[resource_index] += 1
                    sent += 1
                    continue
                target = self._choose_gather_target(
                    u, resource_indices=[resource_index]
                )
                if target is None:
                    if resource_index == 1 and self._send_worker_toward_known_wood(u):
                        kw = (
                            getattr(u.orders[0], "keyword", None) if u.orders else None
                        )
                        # auto_explore is not gathering; counting it filled the
                        # lumberjack cap and left miners on gold/stone.
                        if kw in ("gather", "go"):
                            if old_idx in counts:
                                counts[old_idx] = max(0, counts[old_idx] - 1)
                            if resource_index in counts:
                                counts[resource_index] += 1
                            sent += 1
                    continue
                if _is_already_gathering(u, target):
                    # Same target: keep the running gather order (and the
                    # cargo in transit) instead of resetting it.
                    if old_idx in counts:
                        counts[old_idx] = max(0, counts[old_idx] - 1)
                    if resource_index in counts:
                        counts[resource_index] += 1
                    sent += 1
                    continue
                if u.orders and u.orders[0].keyword in (
                    "auto_explore",
                    "auto_attack",
                    "gather",
                ):
                    u.take_order(["stop"])
                if self._try_send_worker_to_gather_amphibious(u, target):
                    if old_idx in counts:
                        counts[old_idx] = max(0, counts[old_idx] - 1)
                    if resource_index in counts:
                        counts[resource_index] += 1
                    sent += 1
                    continue
                u.take_order(["gather", target.id])
                try:
                    self._gathered_deposits[target] += 1
                except Exception:
                    self._gathered_deposits[target] = 1
                if old_idx in counts:
                    counts[old_idx] = max(0, counts[old_idx] - 1)
                if resource_index in counts:
                    counts[resource_index] += 1
                sent += 1

    def _choose_water_gather_target(self, worker):
        origin = self._world_place_for_unit(worker)
        if origin is None:
            return None
        plane = path_plane(worker)
        deposits = [
            o
            for o in self.perception.union(self.memory)
            if isinstance(o, Deposit)
            and self._gather_target_ok(o)
            and Worker._gather_terrain_ok_for_unit(worker, o)
        ]
        buildings = self._gatherable_building_targets(worker)
        candidates = deposits + buildings
        if candidates:
            deposit = self._pick_nearest_reachable(
                origin, candidates, plane=plane, avoid=True, scan_rest=False, top_k=4
            )
            if deposit is not None:
                return deposit
            return min(
                candidates,
                key=lambda o: square_of_distance(
                    origin.x, origin.y, o.place.x, o.place.y
                ),
            )
        return None

    def _idle_water_workers_gather(self):
        if not self._map_has_water():
            return
        for u in self.units:
            if not is_water_worker(u) or not Worker.has_gather_permissions(u):
                continue
            if not self._water_unit_is_idle_for_ai_orders(u):
                continue
            target = self._choose_water_gather_target(u)
            if target:
                u.take_order(["gather", target.id])
                try:
                    self._gathered_deposits[target] += 1
                except Exception:
                    self._gathered_deposits[target] = 1

    def _count_gatherers_for_resource(self, resource_index):
        n = 0
        for u in getattr(self, "_workers", ()) or ():
            # Count the live gather order even when it sits behind an
            # imperative head (boar lure "attack").
            gather_order = self._worker_gather_order(u)
            if gather_order is not None:
                if self._target_resource_index(
                    getattr(gather_order, "target", None)
                ) == resource_index:
                    n += 1
                continue
            orders = getattr(u, "orders", None) or ()
            if not orders:
                continue
            kw = getattr(orders[0], "keyword", None)
            tgt = getattr(orders[0], "target", None)
            if kw == "pickup":
                indices = self._item_resource_indices(tgt) or ()
                if resource_index in indices:
                    n += 1
        return n

    def _idle_workers_gather(self):
        n_w = max(1, len(getattr(self, "_workers", ()) or ()))
        wood_cap = self._wood_gather_worker_cap(n_w)
        self._ensure_boar_lure()
        for u in self._workers:
            if getattr(u, "_lure_animal", None) is not None:
                self._maintain_boar_lure(u)
                continue
            # The dedicated scout stays on the map: converting it into a
            # lumberjack left the AI blind for minutes (res jl1).
            if self._is_dedicated_scout(u):
                continue
            if u.orders:
                if (
                    self._keep_lumberjacks()
                    and getattr(u.orders[0], "keyword", None) == "auto_explore"
                ):
                    # An explorer that already carries food must finish the
                    # trip: re-tasking it throws the cargo away.
                    if self._worker_is_carrying(u):
                        continue
                    wood_t = self._choose_gather_target(u, resource_indices=[1])
                    if wood_t is not None:
                        u.take_order(["stop"])
                        u.take_order(["gather", wood_t.id])
                        try:
                            self._gathered_deposits[wood_t] += 1
                        except Exception:
                            self._gathered_deposits[wood_t] = 1
                    elif self._send_worker_toward_known_wood(u):
                        pass
                continue
            if getattr(u, "is_inside", False):
                continue
            if self._maintain_worker_herding(u):
                continue
            # Owned sheep already at the TC/mill: slaughter before farms.
            livestock = self._choose_livestock_slaughter_target(u)
            if livestock is not None:
                u.take_order(["attack", livestock.id], imperative=True)
                continue
            lure_kill = self._choose_lure_kill_target(u)
            if lure_kill is not None:
                u.take_order(["attack", lure_kill.id], imperative=True)
                continue
            if self._try_start_boar_lure(u):
                continue
            # Prefer free loot (gold_mint coins) over mining when available
            pickup = self._choose_pickup_target(u)
            if pickup:
                u.take_order(["pickup", pickup.id])
                continue
            target = self._choose_gather_target(u)
            if target:
                idx = self._target_resource_index(target)
                on_wood = self._count_gatherers_for_resource(1)
                if idx == 1 and on_wood >= wood_cap:
                    others = [
                        i
                        for i in range(len(getattr(self, "resources", ()) or ()))
                        if i != 1
                    ]
                    alt = self._choose_gather_target(u, resource_indices=others)
                    if alt is not None:
                        target = alt
                elif (
                    idx != 1
                    and on_wood < wood_cap
                    and self._keep_lumberjacks()
                    and not (
                        idx == 2
                        and self._age_up_needs_food()
                        and self._has_harvestable_food_buildings()
                        and not self._need_wood_for_age_up_farms()
                    )
                ):
                    wood_t = self._choose_gather_target(u, resource_indices=[1])
                    if wood_t is not None:
                        target = wood_t
                    elif self._send_worker_toward_known_wood(u):
                        continue
                if self._try_send_worker_to_gather_amphibious(u, target):
                    continue
                u.take_order(["gather", target.id])
                try:
                    self._gathered_deposits[target] += 1
                except:
                    self._gathered_deposits[target] = 1
                continue
            if self._keep_lumberjacks() and self._send_worker_toward_known_wood(u):
                continue
            claim_target = self._choose_claim_livestock_target(u)
            if claim_target is not None:
                u.take_order(["go", claim_target.id])
                continue
            herd_target = self._choose_herd_target(u)
            if herd_target:
                u.take_order(["herd", herd_target.id], imperative=True)
                continue
            hunt_target = self._choose_hunt_target(u)
            if hunt_target:
                u.take_order(["attack", hunt_target.id], imperative=True)

    def _should_play_this_turn(self):
        players = self.world.cpu_intensive_players()
        turn = players.index(self) * 10 // len(players)
        return self.world.turn % 10 == turn

    def _defensive_routine(self):
        if self._sensible_building is not None:
            if self._sensible_building not in self.units:
                self._sensible_building = None

        # Only pull wounded soldiers back to the main base. Sending every idle
        # fighter to the mining site each AI turn cancels their orders and
        # spams acknowledgments without accomplishing anything useful.
        heal_place = None
        for base_name in self._main_base_type_names():
            for u in self.units:
                if getattr(u, "type_name", None) == base_name:
                    heal_place = getattr(u, "place", None)
                    break
            if heal_place is not None:
                break
        if heal_place is None:
            for u in self.units:
                if getattr(u, "heal_level", 0):
                    heal_place = getattr(u, "place", None)
                    if heal_place is not None:
                        break
        if heal_place is not None:
            wounded = [
                u
                for u in self._idle_fighters
                if u.hp < u.hp_max and u.place is not heal_place
            ]
            if wounded:
                self._send_units(wounded, heal_place)

        # build static defenses (any is_a_gate building workers can build)
        # Beginner/timers: never auto-wall — repeated failed gate builds spam
        # ``cannot_build_here`` (orders queued behind auto_explore, or many
        # workers targeting the same exit).
        if self.AI_type in ("beginner", "timers", "easy"):
            return
        gate_names = self._gate_type_names()
        if self._sensible_building is not None and gate_names:
            gate_name = self._prefer_gate_type_name(gate_names)
            gate = rules.unit_class(gate_name)

            def nearest_exit(u):
                place = getattr(u, "place", None)
                if place is None:
                    return None
                result = sorted(
                    place.exits,
                    key=lambda e: square_of_distance(u.x, u.y, e.x, e.y),
                )
                if result:
                    return result[0]

            e = nearest_exit(self._sensible_building)
            if (
                e is not None
                and not e.is_blocked()
                and gate is not None
                and self.get_object_by_id(e.id) is e
                and not self._gate_build_already_pending(gate_name, e)
                and self.future_nb(gate_name) <= self.nb(gate_name)
                and self.gather(gate.cost, 0)
                and any(worker_can_build(w, gate_name) for w in self._workers)
            ):
                # requisition=True stops auto_explore so the build reaches queue head
                worker_name = self._primary_worker_type_name()
                if worker_name:
                    self.order(
                        1,
                        worker_name,
                        ["build", gate_name, e.id],
                        near=e,
                        requisition=True,
                    )

    def _prefer_gate_type_name(self, gate_names):
        """Prefer cheap dark-age palisade gates over stone gates when both exist."""
        names = list(gate_names or ())
        for preferred in ("palisade_gate", "gate"):
            if preferred in names:
                return preferred
        return names[0]

    def _gate_build_already_pending(self, gate_name, exit_obj):
        """True if a worker already has a gate build (any queue slot) for this exit."""
        exit_id = getattr(exit_obj, "id", None)
        for u in self._workers:
            for o in getattr(u, "orders", ()) or ():
                if getattr(o, "keyword", None) != "build":
                    continue
                t = getattr(o, "type", None)
                tn = getattr(t, "__name__", None) or getattr(t, "type_name", None)
                if tn != gate_name:
                    continue
                target = getattr(o, "target", None)
                if target is exit_obj:
                    return True
                args = getattr(o, "args", None) or ()
                if exit_id is not None and exit_id in args:
                    return True
        return False

    nb_workers_to_get = 10

    def _naval_destroyer_target(self):
        """Target destroyer count for _try_maintain_naval by difficulty."""
        if self.AI_type in ("nightmare", "expert"):
            return 4
        if self.AI_type == "advanced":
            return 3
        if self.AI_type == "intermediate":
            return 2
        return 0

    def _try_maintain_fishing(self):
        """If a dock exists, keep a few water gatherers (rules-driven, not type-hardcoded)."""
        yards = self._naval_yard_type_names()
        if not yards:
            return
        if self.nb(yards[0]) == 0:
            return
        names = self._water_worker_type_names()
        if not names:
            return
        name = names[0]
        want = 3 if self.AI_type in ("nightmare", "expert") else 2
        if self.nb(name) < want and self.future_nb(name) < want:
            self.get(want, name)

    def _try_maintain_naval(self):
        """On water maps, keep a dock and a small navy for crossing / river fights."""
        if not self._map_has_water():
            return
        yards = self._naval_yard_type_names()
        if not yards:
            return
        shipyard = yards[0]
        if self.nb(shipyard) == 0:
            # Requirements (e.g. lumbermill) are pulled by get()/_get_requirements.
            if self.future_nb(shipyard) == 0:
                self.get(1, shipyard)
            return
        # Dock first (including beginner/timers) so Dark Age fishing can start.
        self._try_maintain_fishing()
        if self.AI_type in ("beginner", "timers"):
            return
        boats = self._water_transport_type_names()
        if boats:
            boat = boats[0]
            if self.nb(boat) < 2 and self.future_nb(boat) < 2:
                self.get(2, boat)
                return
        warships = self._water_warship_type_names()
        dd_target = self._naval_destroyer_target()
        if warships and dd_target:
            destroyer = warships[0]
            if self.nb(destroyer) < dd_target and self.future_nb(destroyer) < dd_target:
                self.get(dd_target, destroyer)

    def _try_maintain_air_transports(self):
        """Train a few air transports once their building exists.

        They still scout when idle; ferrying recalls them from auto_explore.
        """
        if self.AI_type in ("beginner", "timers"):
            return
        names = self._air_transport_type_names()
        if not names:
            return
        if not self._has_air_transport_trainer():
            return
        name = names[0]
        want = 2 if self.AI_type in ("nightmare", "expert") else 1
        if self.nb(name) < want and self.future_nb(name) < want:
            self.get(want, name)

    def _is_idle_for_ai_orders(self, unit):
        """True when a unit has no active order (impossible orders are cleared)."""
        if not unit.orders:
            return True
        if unit.orders[0].is_impossible:
            unit.cancel_all_orders()
            return True
        return False

    def _water_unit_is_idle_for_ai_orders(self, unit):
        return self._is_idle_for_ai_orders(unit)

    def _naval_patrol_targets(self):
        """Places naval units should sail toward (enemies, or hostile bases as fallback)."""
        places = []
        seen = set()
        for p in self._enemy_presence:
            p = self._world_place_for_pathfinding(p)
            if p is None or id(p) in seen:
                continue
            seen.add(id(p))
            places.append(p)
        if places:
            return places
        seen = set()
        result = []
        for player in self.world.players:
            if not self.player_is_a_hostile_enemy(player):
                continue
            for unit in player.units:
                place = self._world_place_for_pathfinding(getattr(unit, "place", None))
                if place is None or id(place) in seen:
                    continue
                seen.add(id(place))
                result.append(place)
            if result:
                return result
        water_squares = [
            sq for sq in self.world.squares if getattr(sq, "is_water", False)
        ]
        if water_squares:
            return [water_squares[len(water_squares) // 2]]
        return []

    def _sanitize_water_unit_orders(self):
        """Cancel AI orders that send water units onto land (e.g. boat gather)."""
        for u in self.units:
            if getattr(u, "airground_type", None) != "water":
                continue
            if not u.orders:
                continue
            order = u.orders[0]
            keyword = order.keyword
            if keyword == "gather":
                target = getattr(order, "target", None)
                if target and not Worker._gather_terrain_ok_for_unit(u, target):
                    u.cancel_all_orders()
                continue
            if keyword in ("herd", "auto_explore", "build", "repair"):
                u.cancel_all_orders()
                continue
            if keyword == "go":
                target = getattr(order, "target", None)
                if target is None:
                    continue
                place = (
                    target
                    if hasattr(target, "strict_neighbors")
                    else getattr(target, "place", None)
                )
                if place is None or getattr(place, "is_water", False):
                    continue
                move_target = movement_target_for_unit(u, place, self)
                u.cancel_all_orders()
                if getattr(move_target, "is_water", False):
                    u.take_order(["go", move_target.id], forget_previous=True)

    def _idle_water_workers(self):
        """Return idle water workers to the nearest reachable water square."""
        if not self._map_has_water():
            return
        for u in self.units:
            if getattr(u, "airground_type", None) != "water":
                continue
            if u.speed <= 0 or not self._water_unit_is_idle_for_ai_orders(u):
                continue
            place = u.place
            if place is None:
                continue
            if getattr(place, "is_water", False):
                continue
            neighbors = [
                n
                for n in place.strict_neighbors
                if getattr(n, "is_water", False)
            ]
            if not neighbors:
                continue
            target = min(
                neighbors,
                key=lambda sq: place.shortest_path_distance_to(
                    sq, self, "water"
                ),
            )
            u.take_order(["go", target.id], forget_previous=True)

    def _idle_naval_patrol(self):
        """Send idle boats and warships on water toward enemies or the lake center."""
        if not self._map_has_water():
            return
        targets = self._naval_patrol_targets()
        if not targets:
            return

        for u in self.units:
            if getattr(u, "airground_type", None) != "water":
                continue
            if u.speed <= 0 or getattr(u, "is_inside", False):
                continue
            if not self._water_unit_is_idle_for_ai_orders(u):
                continue
            place = u.place
            if place is None or not getattr(place, "is_water", False):
                continue
            # Boats are transports — keep them free for amphibious landings.
            if getattr(u, "transport_capacity", 0) > 0:
                continue

            best_move = None
            best_key = None
            for target_place in targets:
                move_target = movement_target_for_unit(u, target_place, self)
                if not getattr(move_target, "is_water", False):
                    continue
                if move_target is place:
                    continue
                key = place.shortest_path_distance_to(move_target, self, "water")
                if key is None or key == float("inf"):
                    continue
                if best_key is None or key < best_key:
                    best_key = key
                    best_move = move_target
            if best_move is not None:
                u.take_order(["go", best_move.id], forget_previous=True)

    def _idle_ground_assault_units(self):
        from .worldunit import Soldier

        return [
            u
            for u in self.units
            if isinstance(u, Soldier)
            and getattr(u, "airground_type", None) == "ground"
            and u.speed > 0
            and not getattr(u, "is_inside", False)
            and self._is_idle_for_ai_orders(u)
        ]

    def _enemy_land_assault_targets(self):
        return [
            p
            for p in self._naval_patrol_targets()
            if p is not None and not getattr(p, "is_water", False)
        ]

    def _choose_unload_land_for_transport(self, transport, dest_places):
        """Pick a passable land square to unload onto near the transport / enemy."""
        place = getattr(transport, "place", None)
        if place is None:
            return None
        ag = getattr(transport, "airground_type", None)
        adjacent = []
        if ag == "water":
            for n in place.strict_neighbors:
                if is_passable_land(n):
                    adjacent.append(n)
        elif ag == "air":
            if is_passable_land(place):
                adjacent.append(place)
            for n in place.strict_neighbors:
                if is_passable_land(n):
                    adjacent.append(n)
        if not adjacent:
            return None

        def _score(land):
            best = None
            for dest in dest_places or ():
                dest = self._world_place_for_pathfinding(dest)
                if dest is None:
                    continue
                dist = land.shortest_path_distance_to(dest, self, "ground")
                if dist is None or dist == float("inf"):
                    continue
                if best is None or dist < best:
                    best = dist
            if best is None:
                return (1, 0 if is_land_shore(land) else 1)
            return (0, best)

        return min(adjacent, key=_score)

    def _try_unload_idle_loaded_transports(self):
        """Unload boats/air transports that already carry troops but sit idle.

        `_try_transport_assaults` only sees idle ground soldiers outside a
        transport. After load+sail (or a failed unload), a packed boat can
        park next to an enemy shore forever unless we re-issue unload_all.
        """
        targets = self._enemy_land_assault_targets()
        for transport in self.units:
            if getattr(transport, "transport_capacity", 0) <= 0:
                continue
            if transport.speed <= 0 or getattr(transport, "is_inside", False):
                continue
            inside = getattr(transport, "inside", None)
            if inside is None or not inside.objects:
                continue
            if not any(
                getattr(o, "airground_type", None) == "ground" for o in inside.objects
            ):
                continue
            if transport.orders:
                keywords = _order_keywords(transport.orders)
                if keywords & {"load", "load_all", "unload", "unload_all"}:
                    continue
                if not self._is_idle_for_ai_orders(transport):
                    continue
            unload_land = self._choose_unload_land_for_transport(transport, targets)
            ag = getattr(transport, "airground_type", None)
            if unload_land is not None:
                transport.cancel_all_orders()
                if ag == "water":
                    transport.take_order(
                        ["unload_all", unload_land.id], forget_previous=True
                    )
                else:
                    transport.take_order(
                        ["go", unload_land.id], forget_previous=False
                    )
                    transport.take_order(
                        ["unload_all", unload_land.id], forget_previous=False
                    )
                continue
            if ag != "water" or not targets:
                continue
            # Not adjacent to land yet: sail to a shore next to the enemy, then unload.
            dest = self._world_place_for_pathfinding(targets[0])
            if dest is None:
                continue
            origin = self._world_place_for_unit(transport)
            route = find_amphibious_crossing(origin, dest, self) if origin else None
            if route is None:
                # Fall back: nearest water neighbor of any shore near dest.
                shores = []
                if is_land_shore(dest):
                    shores.append(dest)
                for n in dest.neighbors:
                    if is_land_shore(n) and n not in shores:
                        shores.append(n)
                best_water = None
                best_land = None
                best_dist = None
                for shore in shores:
                    for water in water_neighbors_of_land(shore):
                        dist = self._water_path_distance(transport.place, water)
                        if best_dist is None or dist < best_dist:
                            best_dist = dist
                            best_water = water
                            best_land = shore
                if best_water is None or best_land is None:
                    continue
                unload_water, unload_land = best_water, best_land
            else:
                _load_land, _load_water, unload_water, unload_land = route
            transport.cancel_all_orders()
            transport.take_order(["go", unload_water.id], forget_previous=False)
            transport.take_order(
                ["unload_all", unload_land.id], forget_previous=False
            )

    def _try_transport_assaults(self):
        """Ferry blocked ground troops by boat or air transport toward enemy bases."""
        # Cheap gate: pathfinding below is expensive; skip when no transport exists.
        if not self._available_water_transports() and not self._available_air_transports():
            return
        targets = self._enemy_land_assault_targets()
        if not targets:
            return
        candidates = self._idle_ground_assault_units()
        if not candidates:
            return
        for dest in targets:
            need = self._ground_units_needing_transport(candidates, dest)
            if not need:
                continue
            mode = self._choose_transport_mode(need, dest)
            if mode == "amphibious":
                if not self._available_water_transports():
                    continue
                sent = self._send_ground_units_amphibious(need, dest)
            elif mode == "airborne":
                if not self._available_air_transports():
                    continue
                sent = self._send_ground_units_airborne(need, dest)
            else:
                continue
            if sent:
                sent_ids = {id(u) for u in sent}
                candidates = [u for u in candidates if id(u) not in sent_ids]

    def _try_amphibious_landings(self):
        """Backward-compatible entry point for boat/air assault scheduling."""
        if not self._map_has_water() and not self._available_air_transports():
            return
        self._try_unload_idle_loaded_transports()
        self._try_transport_assaults()

    def play(self):
        if self.AI_type == "timers":
            return
        if not self._should_play_this_turn():
            return
        self._play_memo = {}
        try:
            self._play_body()
        finally:
            self._play_memo = None

    def _play_body(self):
        # print self.number, "plays turn", self.world.turn
        self._update_effect_users_and_workers()
        self._update_time_has_come()
        self._send_workers_to_forgotten_building_sites()
        maintain_terran_recombine(self)
        self._maintain_resource_buildings()
        self._idle_resource_buildings_produce()
        self._maintain_owned_livestock()
        self._idle_workers_gather()
        self._force_wood_dropoff_if_plan_building_ready()
        self._maintain_resource_pickups()
        self._idle_water_workers_gather()
        self._sanitize_water_unit_orders()
        self._idle_water_workers()
        self._try_maintain_naval()
        self._try_maintain_air_transports()
        self._try_amphibious_landings()
        self._idle_naval_patrol()
        # 反隐形：敌人还活着但 AI 什么都看不见时（隐身的孵化场等），
        # 派出探测器扫荡。必须在 _send_explorer 之前，让探测器不被召回。
        self._maintain_hidden_enemy_sweep()
        self._send_explorer()
        self._attacked_this_play = bool(self._attacked_places)
        # A revealed invisible enemy building is a concrete target: send the
        # army there and finish it (otherwise the hidden base survives and
        # the match deadlocks).
        _hidden_places = self._hidden_enemy_attack_places()
        if _hidden_places:
            # 暴雪等价机制：只有**路线威胁已经能压制**的那些平面的
            # TaskForce 才推进。地面路线穿过 sq 1,2 的中立大军，
            # 战斗力不够时地面军队必须留在基地集结，不能送死。
            _strike_units = self._hidden_enemy_committed_strike_units()
            if _strike_units:
                self._eventually_attack(_hidden_places, units=_strike_units)
            self._attacked_places = []
            # 暴雪星际争霸等价机制：除了"移动到目标格"，还要下**绑定单位
            # 句柄**的攻击指令。否则目标选择依赖每 tick 的 perception，
            # 感知一闪烁单位就停手，隐形基地永远打不掉。
            self._order_attack_hidden_buildings(_strike_units)
        elif self._uses_scout_brain():
            self._utility_goal = choose_utility_goal(self)
            if self._utility_goal == "scout":
                if getattr(self, "_scout_sequence_started", None) is None:
                    self._scout_sequence_started = int(
                        getattr(self.world, "time", 0) or 0
                    )
            self._apply_utility_combat()
        elif self._attacked_places:
            self._eventually_attack(self._attacked_places)
            self._attacked_places = []
        elif self.constant_attacks:
            self._eventually_attack(self._enemy_presence)
        else:
            self._defensive_routine()
        # Click the plan age-up before line-upgrade research spends its food/gold.
        # Bank age cost even while any_buildings (blacksmith, …) is still unpaid —
        # otherwise gather() never runs and villagers stay on wood/gold.
        self._click_plan_phase_if_ready()
        if self.research:
            self.idle_buildings_research()
        self._raise_dead()
        stash = self._plan_expensive_wood_reserve(ignore_age_defer=True)
        wood_now = self.resources[1] if len(self.resources) > 1 else 0
        hold_stash = bool(stash) and wood_now >= stash
        # If wood already covers the next barracks/range/stable, place it this
        # turn before a mill or house spends the stash.
        if not hold_stash:
            self._build_a_warehouse_if_useful()
        self._maintain_expansions()
        if not hold_stash:
            self._ensure_housing(min_headroom=0)
        # Age-up before training more workers so 500 food is not spent on villagers.
        # With a working eco, follow the get-line (barracks/range/stable) before
        # flooding extra villagers onto the town center.
        self._click_plan_phase_if_ready()
        worker_type = self._primary_worker_type_name()
        n_workers = len(getattr(self, "_workers", ()) or ())
        hold_workers = self._should_hold_extra_workers(n_workers, worker_type)
        goal = getattr(self, "_utility_goal", None)
        if self._uses_scout_brain() and goal == "age" and n_workers >= 6:
            hold_workers = True
        eco_first = n_workers < 6 or (
            self._uses_scout_brain() and goal == "eco"
        )

        def _maybe_workers():
            if worker_type and not hold_workers:
                self.get(self.nb_workers_to_get, worker_type)

        if self._uses_scout_brain() and goal == "scout":
            _maybe_workers()
        elif eco_first:
            _maybe_workers()
            self._follow_plan_guarded()
        else:
            self._follow_plan_guarded()
            _maybe_workers()
        # 计划行卡死时用已有的生产建筑继续造兵（暴雪 AI 的 extra production）。
        # crazyMod z5：``get 28 canon_plasma`` 的需求链要升级 215 秒，
        # 期间 30 个工人全闲、200 万金币躺着 —— AI 一个兵都不造。
        self._fallback_train_army_when_plan_stalled()
        # 多线补兵：让**每一座**生产建筑都开一条队列，而不是把所有兵
        # 都塞进第一座兵营。分级由 AI_type 决定（beginner 单线，
        # expert/nightmare 多线），完全由 rules 驱动，不认识任何兵种名。
        self._maintain_multi_queue_production()
        # 主动补齐当前计划行缺失的**需求建筑**，不要等到计划走到那个
        # token 才发现造不出来（crazyMod z5 的 accelerateur_de_particules
        # 链会让整行卡 1300 秒）。
        self._ensure_missing_requirement_buildings()
        if hold_stash:
            self._build_a_warehouse_if_useful()
            self._ensure_housing(min_headroom=0)
        reserve = self._plan_expensive_wood_reserve(ignore_age_defer=True)
        farm_w = self._age_up_farm_wood_reserve()
        if reserve and self.resources[1] < to_int("200"):
            self._send_workers_toward_resources([1])
        elif farm_w and self.resources[1] < farm_w:
            self._send_workers_toward_resources([1])

    def _deposit_priority(self, deposit):
        if deposit is None:
            return -100, 0, 0
        try:
            workers = self._gathered_deposits[deposit]
        except:
            workers = 0
            
        # 将字符串资源类型转换为索引
        if hasattr(deposit, "resource_type"):
            if deposit.resource_type == "resource1":
                resource_index = 0  # 对应第一个资源类型
            elif deposit.resource_type == "resource2":
                resource_index = 1  # 对应第二个资源类型
            else:
                try:
                    # 从resource3开始解析数字
                    resource_index = int(deposit.resource_type[8:]) - 1
                except (ValueError, AttributeError):
                    resource_index = 0  # 默认使用第一个资源类型
        else:
            resource_index = 0
            
        # The resources difference is taken into account only if the difference is significant.
        return (
            -self.resources[resource_index] // 10,
            -workers,
            deposit.id,
        )  # deterministic (avoid sync errors)

    def _update_effect_users_and_workers(self):
        self._workers = []
        self._gathered_deposits = {}
        self._building_sites = []
        self._raise_dead_users = []
        self._teleportation_users = []
        self._cataclysm_users = []
        self._detector_users = []
        self._summon_users = []
        # Native detector units (is_a_detector): used to sweep for hidden
        # enemies (invisible / cloaked buildings) the AI cannot otherwise see.
        self._detector_units = []

        # 按ID排序单位，确保处理顺序一致
        sorted_units = sorted(self.units, key=lambda u: u.id)
        for u in sorted_units:
            if is_land_economy_worker(u):
                self._workers.append(u)
                if u.orders and u.orders[0].keyword == "gather":
                    try:
                        self._gathered_deposits[u.orders[0].target] += 1
                    except:
                        self._gathered_deposits[u.orders[0].target] = 1
            elif isinstance(u, BuildingSite):
                self._building_sites.append(u)

            # 记录原生探测器单位（is_a_detector），用于反隐形的搜索。
            if getattr(u, "is_a_detector", False):
                self._detector_units.append(u)
            
            # 检查 can_use - 按字母顺序排序确保顺序一致
            sorted_can_use = sorted(u.can_use)
            for a in sorted_can_use:
                if not UseOrder.is_allowed(u, a):
                    continue
                e = rules.get(a, "effect")
                if not e:
                    continue
                elif e[0] == "raise_dead":
                    self._raise_dead_users.append((u, a))
                elif e[0] == "teleportation":
                    self._teleportation_users.append((u, a))
                elif e[0] == "summon":
                    for item in e[1:]:
                        if rules.get(item, "harm_level"):
                            self._cataclysm_users.append((u, a))
                        if rules.get(item, "is_a_detector"):
                            self._detector_users.append((u, a))
                        if rules.get(item, "damage"):
                            self._summon_users.append((u, a))
            
            # 检查 can_use_tech - 按字母顺序排序确保顺序一致
            if hasattr(u, 'can_use_tech'):
                sorted_can_use_tech = sorted(u.can_use_tech)
                for a in sorted_can_use_tech:
                    if not UseOrder.is_allowed(u, a):
                        continue
                    e = rules.get(a, "effect")
                    if not e:
                        continue
                    elif e[0] == "raise_dead":
                        self._raise_dead_users.append((u, a))
                    elif e[0] == "teleportation":
                        self._teleportation_users.append((u, a))
                    elif e[0] == "summon":
                        for item in e[1:]:
                            if rules.get(item, "harm_level"):
                                self._cataclysm_users.append((u, a))
                            if rules.get(item, "is_a_detector"):
                                self._detector_users.append((u, a))
                            if rules.get(item, "damage"):
                                self._summon_users.append((u, a))
            
            # 检查 can_use_skill - 按字母顺序排序确保顺序一致
            if hasattr(u, 'can_use_skill'):
                sorted_can_use_skill = sorted(u.can_use_skill)
                for a in sorted_can_use_skill:
                    if not UseOrder.is_allowed(u, a):
                        continue
                    e = rules.get(a, "effect")
                    if not e:
                        continue
                    elif e[0] == "raise_dead":
                        self._raise_dead_users.append((u, a))
                    elif e[0] == "teleportation":
                        self._teleportation_users.append((u, a))
                    elif e[0] == "summon":
                        for item in e[1:]:
                            if rules.get(item, "harm_level"):
                                self._cataclysm_users.append((u, a))
                            if rules.get(item, "is_a_detector"):
                                self._detector_users.append((u, a))
                            if rules.get(item, "damage"):
                                self._summon_users.append((u, a))

    def _raise_dead(self):
        for u, a in self._raise_dead_users:
            if u.place in self._places_with_corpses:
                u.take_order(
                    ["use", a, u.place.id]
                )  # optional target will be eventually ignored

    def missing_resources(self, cost):
        result = []
        for i, c in enumerate(cost):
            if c > self.resources[i]:
                result.append(i)
        return result

    def unit_class(self, name):
        return rules.unit_class(name)

    def _unit_is_on_transport_mission(self, unit):
        """True when a transport is loading, unloading, or already carrying troops."""
        if getattr(unit, "transport_capacity", 0) <= 0:
            return False
        inside = getattr(unit, "inside", None)
        if inside and getattr(inside, "objects", None):
            return True
        for o in getattr(unit, "orders", None) or ():
            if getattr(o, "keyword", None) in (
                "load",
                "load_all",
                "unload",
                "unload_all",
            ):
                return True
        return False

    def best_explorers(self):
        return sorted(
            [
                u
                for u in self.units
                if u.speed > 0
                and getattr(u, "airground_type", "ground") != "water"
                and not (u.orders and u.orders[0].keyword == "upgrade_to")
                and not self._is_livestock_unit(u)
                and not self._unit_is_on_transport_mission(u)
                # A worker carrying cargo must finish its trip home first;
                # conscripting it as scout here threw the load away and
                # walked it across the map (WC3 b2 repro).
                and not self._worker_is_carrying(u)
            ],
            key=value_as_an_explorer,
            reverse=True,
        )

    def _enemy_is_known(self):
        """True once the AI has spotted (or remembers) the enemy.

        ``_enemy_presence`` is refreshed every 500 ms from the perception /
        memory snapshot, so it is the cheapest reliable "have I seen the
        enemy yet?" flag the AI has.
        """
        known = bool(getattr(self, "_enemy_presence", None))
        if known:
            # Remember that the enemy exists, even after it goes invisible.
            # The hidden-enemy sweep uses this to tell "the enemy is hiding"
            # from "the enemy has not been found yet".
            self._ever_saw_enemy = True
        elif not getattr(self, "_ever_saw_enemy", False):
            # Enemy buildings count as "seen" too: a base of invisible
            # buildings is only visible to the AI once a detector reveals
            # it, but the surrounding visible buildings mark the spot.
            if self._perceived_enemy_buildings():
                self._ever_saw_enemy = True
        return known

    # ------------------------------------------------------------------
    # Hidden-enemy sweep (反隐形)
    # ------------------------------------------------------------------
    #
    # Some mods give buildings ``is_invisible 1`` (crazyMod's Zerg hatchery
    # ``couveuse``, necromancer towers, …).  Those buildings never show up in
    # ``perception``, so the AI sees no enemy buildings at all — but the
    # enemy player is still alive and keeps producing units, so the match
    # deadlocks forever (the AI never finds the last building to destroy).
    #
    # The signature of that situation:
    #   * a hostile player is still alive (has units), and
    #   * the AI perceives **no enemy building** (they were all destroyed,
    #     or they are invisible), while it may still see enemy *units*.
    #
    # The fix: in that situation, dispatch the detector units
    # (``is_a_detector``) to sweep the map.  Detectors reveal invisible
    # enemies within ``detection_range`` (see ``World._update_detection``),
    # which puts the hidden building back into ``perception`` and re-enables
    # the normal attack logic.

    def _perceived_enemy_buildings(self):
        """Enemy buildings the AI currently perceives (visible ones).

        Invisible / cloaked buildings are deliberately excluded: they only
        appear in the perception while a detector happens to reveal them
        (see ``World._update_detection``, which rebuilds ``detected_units``
        every tick).  Counting them here would make the sweep start and stop
        every single tick — the detector would see the hatchery, the sweep
        would stop, the detector would walk away, the hatchery would vanish
        again, and the sweep would restart.  The hidden buildings are tracked
        separately, in ``_remember_detected_hidden_buildings``.
        """
        result = []
        append = result.append
        for o in getattr(self, "perception", ()) or ():
            # Round 6: Entity declares is_a_building / is_invisible /
            # is_cloaked as class-level defaults, so plain attribute loads
            # replace the getattr reflection. The except branch keeps the
            # exact old semantics for duck-typed stubs (missing attribute ->
            # its old default) instead of skipping the object.
            try:
                if not o.is_a_building:
                    continue
                invisible = o.is_invisible
                cloaked = o.is_cloaked
            except AttributeError:
                if not getattr(o, "is_a_building", False):
                    continue
                invisible = getattr(o, "is_invisible", False)
                cloaked = getattr(o, "is_cloaked", False)
            if invisible or cloaked:
                continue
            try:
                if not self.is_an_enemy(o):
                    continue
            except Exception:
                continue
            append(o)
        return result

    def _detected_enemy_buildings(self):
        """Invisible enemy buildings the AI's detectors have revealed.

        ``World._update_detection`` rebuilds ``detected_units`` from scratch on
        every tick, so a detector that walks past the hidden hatchery reveals
        it for a single tick only.  The AI must not lose the target again
        right away: it needs the building's square to send the army to.

        This is the AI-side counterpart of the fog-of-war memory (which
        deliberately skips invisible objects — see ``_py_bulk_memorize``).
        Here we keep a *short-lived* private note of the squares where a
        detector revealed an invisible enemy building.
        """
        result = []
        try:
            detected = getattr(self, "detected_units", None)
        except Exception:
            detected = None
        if not detected:
            return result
        for o in detected:
            if not getattr(o, "is_a_building", False):
                continue
            try:
                if not self.is_an_enemy(o):
                    continue
            except Exception:
                continue
            result.append(o)
        return result

    def _remember_detected_hidden_buildings(self):
        """Note the squares where a detector revealed an invisible building.

        The note is what makes the follow-up attack possible: the detection
        itself lasts one tick, but the AI has to walk its army over there.
        """
        revealed = self._detected_enemy_buildings()
        if not revealed:
            return
        notes = getattr(self, "_hidden_building_notes", None)
        if notes is None:
            notes = {}
            self._hidden_building_notes = notes
        now = getattr(self.world, "time", 0) or 0
        for b in revealed:
            place = getattr(b, "place", None)
            if place is None:
                continue
            type_name = getattr(b, "type_name", "")
            # 暴雪等价机制：记忆的是**单位句柄**，不是格子。一格之上可能有
            # 多个隐形建筑（couveuse / termitiere / laboratoire_larvaire），
            # 如果只用 ``id(place)`` 做键，后一个会覆盖前一个，导致只有
            # 最后被侦测到的那个进入攻击名单 —— 其余隐形建筑永远打不掉。
            notes[(id(place), type_name, getattr(b, "id", None))] = (
                place,
                now,
                type_name,
                getattr(b, "id", None),
            )
            # 暴雪等价机制：AI 有一张 **"敌方基地可疑位置"** 表。
            # 一旦某个格子被探测器扫到过有隐形建筑，这个格子就**永久**
            # 留在 AI 的怀疑名单里 —— 即使那一栋楼被拆掉了，敌人随时
            # 可能在原地重建（crazyMod 的 Zerg 就是在同一格重建 couveuse
            # / pouponniere / laboratoire_larvaire）。如果 AI 把这条记录
            # 一起忘掉，重建后的隐形基地就再也找不回来了。
            suspects = getattr(self, "_hidden_base_suspects", None)
            if suspects is None:
                suspects = {}
                self._hidden_base_suspects = suspects
            suspects[id(place)] = (place, now, type_name)

    def _hidden_base_suspect_places(self):
        """Squares where an invisible enemy building was EVER detected.

        暴雪等价机制：AI 的 "suspicious base locations" 列表是**永久**的。
        敌方基地被摧毁后，AI 依然会派探测器回到那个位置，因为敌人可能
        在那里重建 —— 这正是暴雪 AI 不会"漏掉重建的隐形基地"的原因。

        这里返回所有曾经侦测到过隐形建筑的格子（同一格可能先后放过
        多个不同类型的隐形建筑，键是格子的 ``id``）。
        """
        suspects = getattr(self, "_hidden_base_suspects", None)
        if not suspects:
            return []
        result = []
        for key, entry in suspects.items():
            place = entry[0]
            if place is None:
                continue
            result.append(place)
        result.sort(key=lambda p: getattr(p, "id", 0))
        return result

    def _hidden_building_notes_alive(self):
        """Hidden buildings the AI still has a valid note about.

        A note is dropped only when the building is gone (destroyed).  It is
        *not* dropped after a timeout: a detector that walked past the
        hatchery revealed it for good — the AI now knows where it stands,
        and it must keep sending the army there until the hatchery is dead.
        Timing the note out would let the AI forget the target while the
        army was still walking over, and the hidden base would survive.

        暴雪等价机制：**升级不改变 AI 的记忆**。crazyMod 的虫族把
        ``couveuse`` 升级成 ``pouponniere`` 时，引擎会**删掉旧建筑、
        生成一个新句柄的新建筑**（见 ``UpgradeToOrder.complete``）。如果
        笔记只认死句柄，升级的一瞬间 AI 就把目标"忘光"了 —— 而探测器
        往往因为该格在敌方火力范围内而无法靠近重新侦测，于是隐形基地
        永远打不掉（crazyMod z5 / seed=5 实测：30 分钟超时，pouponniere
        满血 100000 存活，AI 的可疑格表里有 0,0 / 0,1，笔记却是空的）。

        所以：句柄失效时，按**类型血脉**在同一格重新认领建筑 ——
        ``pouponniere`` 的 ``is_a`` 链里有 ``couveuse``，因此它是
        "同一栋楼"的新形态。笔记随之改绑到新句柄。
        """
        notes = getattr(self, "_hidden_building_notes", None)
        if not notes:
            return []
        alive = []
        for key, entry in list(notes.items()):
            place, seen_at, type_name, building_id = entry
            building = self._alive_building_at(place, type_name, building_id)
            if building is None:
                # 句柄失效：可能是升级换了新句柄，也可能是原地重建。
                # 只要那一格上还有同一血脉的隐形建筑，就改绑过去。
                building = self._upgraded_hidden_building_at(place, type_name)
                if building is None:
                    del notes[key]
                    continue
                new_key = (
                    id(place),
                    getattr(building, "type_name", type_name),
                    getattr(building, "id", None),
                )
                notes[new_key] = (
                    place,
                    seen_at,
                    getattr(building, "type_name", type_name),
                    getattr(building, "id", None),
                )
                if new_key != key:
                    del notes[key]
            alive.append(building)
        return alive

    def _upgraded_hidden_building_at(self, place, type_name):
        """The invisible enemy building at ``place`` that continues ``type_name``.

        暴雪等价机制：AI 记住的是**敌方基地的位置和血脉**，不是某个具体
        的建筑句柄。虫族的 ``couveuse → pouponniere →
        laboratoire_larvaire → fertiliseur_transgenetique`` 是一条升级链
        （后者的 ``is_a`` 里有前者），所以升级后的新建筑仍然是"AI 知道
        的那栋楼"，AI 应当继续打它。

        只在同一格上找，且必须仍然是**隐形**的敌方建筑 —— 否则 AI 会把
        旁边可见的建筑误当成目标。
        """
        if place is None or not type_name:
            return None
        best = None
        for p in getattr(self.world, "players", ()) or ():
            if p is self:
                continue
            try:
                if not self.player_is_a_hostile_enemy(p):
                    continue
            except Exception:
                continue
            for u in getattr(p, "units", ()) or ():
                if not getattr(u, "is_a_building", False):
                    continue
                if getattr(u, "place", None) is not place:
                    continue
                if not (
                    getattr(u, "is_invisible", False)
                    or getattr(u, "is_cloaked", False)
                ):
                    continue
                name = getattr(u, "type_name", "")
                if name == type_name:
                    return u
                if self._unit_is_a(u, type_name):
                    # 同一条升级链上的更高形态：优先选最接近原型的那个。
                    if best is None:
                        best = u
                    elif self._unit_is_a(u, getattr(best, "type_name", "")):
                        best = u
        return best

    def _unit_is_a(self, unit, ancestor_name):
        """True when ``unit``'s type inherits from ``ancestor_name``.

        暴雪等价机制：AI 判断"这是不是同一栋楼的升级形态"时，用的是单位
        自己身上的 ``is_a`` 血脉（``expanded_is_a``），而不是硬编码的
        类型名 —— 这样 mods 自己的升级链（crazyMod 虫族的
        ``couveuse → pouponniere → laboratorio_larvaire``）都能认出来。

        ``expanded_is_a`` 是实例属性（见 ``CreatureAttributes.__init__``），
        所以这里优先读实例；读不到再退回类属性。
        """
        if not ancestor_name:
            return False
        if getattr(unit, "type_name", "") == ancestor_name:
            return True
        expanded = getattr(unit, "expanded_is_a", None)
        if expanded is None:
            cls = type(unit)
            expanded = getattr(cls, "expanded_is_a", ()) or ()
        return ancestor_name in expanded

    def _alive_building_at(self, place, type_name="", building_id=None):
        """The (still living) enemy building of ``type_name`` at ``place``.

        ``building_id`` narrows it down to one specific building, so that two
        invisible buildings standing on the same square are tracked
        independently (a square can hold e.g. ``couveuse`` + ``termitiere``).
        """
        for p in getattr(self.world, "players", ()) or ():
            if p is self:
                continue
            try:
                if not self.player_is_a_hostile_enemy(p):
                    continue
            except Exception:
                continue
            for u in getattr(p, "units", ()) or ():
                if not getattr(u, "is_a_building", False):
                    continue
                if getattr(u, "place", None) is not place:
                    continue
                if type_name and getattr(u, "type_name", "") != type_name:
                    continue
                if building_id is not None and getattr(u, "id", None) != building_id:
                    continue
                return u
        return None

    def _hidden_enemy_attack_places(self):
        """Squares where a revealed invisible building stands.

        These are handed to the regular attack machinery so the army actually
        walks over and destroys the hidden base.
        """
        places = []
        seen = set()
        for b in self._hidden_building_notes_alive():
            place = getattr(b, "place", None)
            if place is None:
                continue
            pid = id(place)
            if pid in seen:
                continue
            seen.add(pid)
            places.append(place)
        places.sort(key=lambda p: getattr(p, "id", 0))
        return places

    def _hidden_enemy_attack_targets(self):
        """The revealed invisible enemy buildings themselves (not just squares).

        暴雪星际争霸等价机制：AI 记住的是**单位句柄**，不是坐标。攻击指令
        绑定到单位 id 后，即使目标当前不在视野里（隐形 + 探测器走开了），
        攻击依然会一直持续到目标死亡。

        本仓库里对应的就是 ``revealed_units`` + ``AttackOrder``：
        ``AttackAction.can_attack`` 在 ``forced=True``（orders[0].keyword ==
        "attack" 且目标一致）时跳过"敌对"与"视野"两项检查。
        """
        result = []
        seen = set()
        for b in self._hidden_building_notes_alive():
            bid = getattr(b, "id", None)
            if bid is None or bid in seen:
                continue
            seen.add(bid)
            result.append(b)
        return result

    def _has_handle_bound_attack(self, unit):
        """True when ``unit`` is executing a handle-bound attack order.

        暴雪星际争霸等价机制：AI 下达的攻击指令绑定**单位 id**（而不是
        坐标），并且**在目标被摧毁之前不会被普通指令替换**。这类单位
        正在前往隐形目标（couveuse）的路上，任何"移动到某个格子"的
        普通指令都必须让路。

        判据：队首指令是 ``attack``，且目标是一个仍然活着的隐形敌方
        建筑（即 AI 已经侦测到的隐形基地）。
        """
        orders = getattr(unit, "orders", None) or ()
        if not orders:
            return False
        o = orders[0]
        if getattr(o, "keyword", None) != "attack":
            return False
        target = getattr(o, "target", None)
        if target is None:
            return False
        if getattr(target, "hp", 0) <= 0:
            return False
        try:
            notes = self._hidden_building_notes_alive()
        except Exception:
            return False
        return any(t is target for t in notes)

    def _hidden_enemy_strike_units(self):
        """The units that should form the strike force against a hidden base.

        暴雪星际争霸等价机制：**整支部队**（strike group）一起推进，而不是
        一个单位一个单位地送死（"trickle"）。

        这里和 ``_idle_fighters`` 的区别有三处，都是被 crazyMod 逼出来的：

        1. **空中单位必须算数**。``_idle_fighters`` 会排除
           ``airground_type == "air" and transport_capacity > 0`` 的单位
           （那些是运输机）。但 crazyMod 的机器人阵营唯一的空中武器
           ``vaisseau_laser`` 恰好带 ``transport_capacity 1``，于是它永远
           进不了进攻部队。而地面路线 8→9→6→**7**→4→3→2 必经 sq 7 的
           120 人中立大军（``computer_only ... technique``，对机器人阵营
           是敌对的），地面部队在那儿全灭；空中路线 8→**5**→2 直飞
           24000mm，绕开堵截。

        2. **只挑真能走到目标的单位**。``_unit_can_reach`` 用的是该单位
           自己的寻路平面（air / ground / water），所以空中单位会自动
           选中那条能通行的路线。

        3. **已经在路上的单位要算在内**。攻击指令一旦下达，``_idle_fighters``
           就再也看不到这些单位了（它们有 orders），下一帧就"掉队"。
           暴雪的做法是 AI 记住自己的打击编队并持续维持它。
        """
        targets = self._hidden_enemy_attack_targets()
        if not targets:
            return []

        candidates = []
        seen = set()
        for u in list(self.units) + list(self._idle_fighters):
            uid = getattr(u, "id", None)
            if uid is not None:
                if uid in seen:
                    continue
                seen.add(uid)
            if getattr(u, "is_a_building", False):
                continue
            if getattr(u, "is_inside", False):
                continue
            if self._is_livestock_unit(u):
                continue
            if not isinstance(u, Soldier):
                continue
            if not getattr(u, "speed", 0):
                continue
            # 必须能打到建筑：有近战或远程伤害。
            if not (getattr(u, "mdg", 0) or getattr(u, "rdg", 0)):
                continue
            # 已经在执行绑定句柄攻击指令的单位：保持原状，不要重复下指令
            # （重新下指令会 cancel 掉旧的，再来一次"每帧重下"的乒乓）。
            o = u.orders[0] if u.orders else None
            if (
                o is not None
                and getattr(o, "keyword", None) == "attack"
                and any(getattr(o, "target", None) is t for t in targets)
            ):
                continue
            candidates.append(u)

        reachable = []
        for u in candidates:
            # 只要能到达**其中任意一个**隐形目标即可参战
            # （一格之上可能有多个隐形建筑，句柄各自独立）。
            ok = False
            for t in targets:
                try:
                    if self._unit_can_reach(u, getattr(t, "place", None)):
                        ok = True
                        break
                except Exception:
                    continue
            if not ok:
                continue
            reachable.append(u)
        return reachable

    def _hidden_enemy_committed_strike_units(self):
        """The strike units whose own plane may advance right now.

        暴雪等价机制：**每个寻路平面单独编一个 TaskForce**，每个
        TaskForce 自己判断"我的战斗力够不够打通这条路线"。
        空中 TaskForce 的路线绕开 sq 1,2 的中立大军（威胁 0）可以推进；
        地面 TaskForce 要硬闯那 120 人 + 20 座攻城炮，战斗力不够就
        继续在基地集结。

        一个平面的通行证**不是**全体的通行证：crazyMod z5 / seed=5 实测，
        地面军队（46 个单位）跟着空军的通行证冲进 sq 1,2，2 分钟内
        46 → 7 全灭；而同一时刻空中单位沿着 ``2,0 → 1,0 → 0,0``
        绕开堵截，独立把隐形孵化场打掉了。
        """
        units = self._hidden_enemy_strike_units()
        if not units:
            return []
        targets = self._hidden_enemy_attack_targets()
        if not targets:
            return []
        ready_planes = self._hidden_enemy_strike_planes_ready(units, targets)
        if not ready_planes:
            return []
        return [
            u for u in units
            if (getattr(u, "airground_type", None) or "ground") in ready_planes
        ]

    def _hidden_enemy_route_threat(self, unit, place):
        """The enemy menace the strike group meets on the way to ``place``.

        暴雪等价机制：SC2 的 AI 在派出一支打击编队之前，会先用
        ``CAI::CalculateCombatState`` 估算这条路线上的敌军总威胁，
        只有当编队的 ``CombatStrength`` 足够时才真正发起进攻。
        否则 AI 会先继续集结兵力，而不是把先头部队一个个送掉。

        这里返回路线上**最大**的 ``enemy_menace``（而不是总和）：总和
        会把路过的每一个格子都算进去，导致门槛高得永远无法达成；最
        大值才是"最坏遭遇点"的威胁，符合暴雪"路线上最强敌军"的估算。

        找不到路径时返回 0（没有已知威胁 —— 例如空中路线绕开了地面
        大军），此时不设门槛。
        """
        try:
            path = self._unit_path(unit, place, places=True) or []
        except Exception:
            return 0
        threat = 0
        for p in path:
            try:
                m = int(self._enemy_menace.get(p, 0) or 0)
            except (TypeError, ValueError):
                m = 0
            if m > threat:
                threat = m
        return threat

    def _hidden_enemy_strike_planes_ready(self, units, targets):
        """The path planes whose strike group is strong enough to be committed.

        暴雪等价机制：SC2 的 AI 为每个**寻路平面**单独编一个 TaskForce，
        每个 TaskForce 自己判断"我的战斗力够不够打通这条路线"。
        空中 TaskForce 的路线绕开地面大军（威胁 0）可以推进，
        地面 TaskForce 的路线要穿过 sq 1,2 的 120 人中立大军，
        战斗力不够就继续集结 —— 两个 TaskForce 互不干涉。

        返回可以推进的平面集合（``{"air"}`` / ``{"ground"}`` /
        ``{"ground", "air"}`` / 空集）。

        暴雪等价机制的第二个要点：**一个平面的通行证不是全体的通行证**。
        空中 TaskForce 合格不代表地面 TaskForce 合格，反之亦然。
        crazyMod z5 / seed=5 的实测：地面军队（46 个单位）被放进 sq 1,2
        的攻城炮阵地，2 分钟内 46 → 7 全灭；而同一时刻空中单位沿着
        ``2,0 → 1,0 → 0,0`` 绕开中立大军，把隐形孵化场打掉了。
        """
        ready = set()
        if not units or not targets:
            return ready
        planes = {}
        for u in units:
            plane = getattr(u, "airground_type", None) or "ground"
            planes.setdefault(plane, []).append(u)
        for plane, group in planes.items():
            if not group:
                continue
            force = 0
            for u in group:
                try:
                    force += int(getattr(u, "menace", 0) or 0)
                except (TypeError, ValueError):
                    continue
            if force <= 0:
                continue
            threat = 0
            for t in targets:
                place = getattr(t, "place", None)
                if place is None:
                    continue
                th = self._hidden_enemy_route_threat(group[0], place)
                if th > threat:
                    threat = th
            if threat <= 0:
                # 路线上没有已知敌军 —— 直接推进。
                #
                # 这里也覆盖了"空中路线绕开地面大军"的情况：crazyMod 的
                # ``vaisseau_laser`` 走 8->5->2，压根不经过 sq 1,2 的
                # 120 人中立大军，所以它的路线威胁是 0 —— 它是唯一能把
                # 隐形基地打掉的路线，不能因为"地面有大军"就把它拦下。
                ready.add(plane)
                continue
            if force * 100 >= threat * self._hidden_strike_force_ratio:
                ready.add(plane)
        return ready

    def _hidden_enemy_strike_group_ready(self, units, targets):
        """True when at least one strike plane is strong enough to be committed.

        暴雪等价机制：打击编队（``TaskForce``）必须**成建制**推进。
        SC2 AI 从不把单个单位送去碰瓷 —— 它等编队集结到足以压制路线
        上的敌军之后再一起推进。

        这个门槛是 crazyMod ``z5`` 死锁的关键修复。实测数据：

        * 敌方 ``technique`` 中立大军在 sq ``1,2``，120 人、总 menace
          31 万，其中有 20 座 ``catapult``（单发 14000 伤害）。
        * 机器人的 ``tireur_magnetique`` / ``capteur_mobile`` 的
          ``hp_max`` 只有 8~10 —— 攻城车一发秒杀。
        * 反隐形层启用后，机器人会把它**仅有**的 1~3 个兵直接送进这
          支大军，423 个单位全灭，隐形基地永远打不掉（seed=42 失败）。
        * 关掉反隐形层反而能赢：AI 会先集结 30~147 个兵（menace 29 万）
          再推进，t=1382s 推掉隐形基地。

        所以规则是：**编队总 menace 必须达到路线威胁的一个比例**，
        且**编队规模至少 2 个单位**（一个单位不算编队）。
        """
        return bool(self._hidden_enemy_strike_planes_ready(units, targets))

    def _order_attack_hidden_buildings(self, units):
        """Give ``units`` a handle-bound attack order on the hidden buildings.

        暴雪星际争霸等价机制（见 ``_hidden_enemy_attack_targets``）：
        攻击指令绑定**单位 id**，而不是"移动到某个格子"。

        与 ``_send_units`` 的 "go" 指令的本质区别：
          * "go <square>" 只移动；目标选择交给 ``decide()`` →
            ``known_enemies()``，而后者过滤掉不在 perception 里的对象 ——
            感知一闪烁，单位就站着不动（crazyMod 电脑不拆隐形孵化场的
            直接原因）。
          * "attack <id>" + ``imperative=True`` 会让
            ``AttackAction.can_attack`` 返回 True（``forced`` 路径），
            单位会一路走到目标跟前并持续开火，直到建筑被摧毁。

        返回成功下达指令的单位数。
        """
        targets = self._hidden_enemy_attack_targets()
        if not targets or not units:
            return 0
        # 暴雪等价机制：打击编队必须先集结到足以压制路线威胁的规模，
        # 否则只会白白送死（crazyMod z5 / seed=42：1~3 个兵被 20 座
        # catapult 一发秒杀，全军覆没）。
        #
        # **按平面分别判定**：空中 TaskForce 绕开 sq 1,2 的中立大军，
        # 地面 TaskForce 要硬闯。空中合格不代表地面合格 —— 否则地面
        # 军队会跟着空军的通行证一起冲进攻城炮阵地（seed=5 实测：
        # 46 个地面单位 2 分钟内全灭，而空军独立把隐形孵化场打掉了）。
        ready_planes = self._hidden_enemy_strike_planes_ready(units, targets)
        if not ready_planes:
            return 0
        issued = 0
        for u in units:
            if getattr(u, "is_a_building", False):
                continue
            if not getattr(u, "speed", 0):
                # 建筑/静止单位打不了移动目标，但也可能能打建筑
                if not (getattr(u, "mdg", 0) or getattr(u, "rdg", 0)):
                    continue
            plane = getattr(u, "airground_type", None) or "ground"
            if plane not in ready_planes:
                # 这个平面的 TaskForce 还没集结到足以打通路线的规模：
                # 留在基地继续集结，不要送死。
                continue
            target = None
            for t in targets:
                if not self._unit_can_reach(u, getattr(t, "place", None)):
                    continue
                target = t
                break
            if target is None:
                continue
            # 已经带着同一条绑定攻击指令 → 不要重下。重下会先
            # ``cancel_all_orders()``，把"正在飞行途中"的攻击指令冲掉，
            # 单位就会在半路停下来（crazyMod：空中飞船飞到一半就掉头）。
            o = u.orders[0] if u.orders else None
            if (
                o is not None
                and getattr(o, "keyword", None) == "attack"
                and getattr(o, "target", None) is target
                and not getattr(o, "is_impossible", False)
            ):
                issued += 1
                continue
            try:
                u.take_order(["attack", target.id], imperative=True)
            except Exception:
                continue
            orders = getattr(u, "orders", None) or []
            if orders and not getattr(orders[0], "is_impossible", False):
                issued += 1
        return issued

    def _hostile_players_still_alive(self):
        """Hostile players that are still in the match and still have units."""
        world = getattr(self, "world", None)
        players = getattr(world, "players", None) or ()
        result = []
        for p in players:
            if p is self:
                continue
            if not self.player_is_a_hostile_enemy(p):
                continue
            if not getattr(p, "is_playing", True):
                continue
            if not p.units:
                continue
            result.append(p)
        return result

    def _hidden_enemy_needs_sweep(self):
        """True when a hostile player is alive but no enemy building is seen.

        Returns False when the AI still perceives an enemy building (nothing
        hidden to hunt), when no hostile player is left (the enemy really is
        dead), or when the AI has never seen the enemy at all (that is the
        scout's job, not the detectors').

        This describes the *situation*, not the means: the AI may still have
        to build a detector first (see ``_ensure_mobile_detector``).
        """
        # An enemy building is visible → nothing hidden to hunt for.
        if self._perceived_enemy_buildings():
            # …unless the AI already knows about a hidden building that is
            # still standing: a detector must stay next to it, otherwise it
            # goes invisible again and the army loses the target.
            if not self._hidden_building_notes_alive():
                # …or unless the AI knows where a hidden building *used to*
                # stand.  The enemy may rebuild an invisible building there
                # at any moment, so the detector must keep watching that
                # square (Blizzard's AI keeps a permanent list of
                # "suspicious base locations").
                if not self._hidden_base_suspect_places():
                    return False

        # The AI must have seen the enemy before.  Otherwise this is just the
        # opening of the match: the regular scout (``_send_explorer``) is
        # responsible for finding the enemy, and dispatching the detectors
        # right away would only slow the opening down.
        if not getattr(self, "_ever_saw_enemy", False):
            return False

        if not self._hostile_players_still_alive():
            return False

        return True

    def _sweeping_for_hidden_enemy(self):
        """True while the AI is actively hunting a hidden enemy.

        Used to keep the sweep detectors out of the explorer's recall logic.
        """
        return bool(getattr(self, "_hidden_enemy_sweep_active", False))

    def _is_sweeping_detector(self, unit):
        """True when ``unit`` is a detector on a sweep / park mission.

        暴雪等价机制：被指派了侦察任务的单位不会被普通移动指令打断。
        只有两种情况算"在执行任务"：

        1. **正在前往可疑格**（扫荡任务）：探测器带着一条 "go <可疑格>"
           指令 —— 这条指令的目标正是 AI 自己分配的扫荡目标。
        2. **已经停在隐形建筑上**（驻守任务）：探测器已经站在隐形基地
           那一格，必须留在那里保持侦测，否则建筑重新隐形，军队就失去
           目标。

        这两种情况之外的探测器（刚刚被造出来、还没派任务的）不算 ——
        它们仍然可以被普通进攻指令调走。
        """
        if not getattr(unit, "is_a_detector", False):
            return False
        try:
            detectors = self._sweep_detector_units()
        except Exception:
            return False
        if not any(unit is d for d in detectors):
            return False
        # 2) Parked on a known hidden building: stay there.
        parked = getattr(self, "_hidden_building_parked", None)
        if parked is not None and unit is parked:
            return True
        # 1) On the way to a sweep target.
        orders = getattr(unit, "orders", None) or ()
        if not orders:
            return False
        o = orders[0]
        if getattr(o, "keyword", None) != "go":
            return False
        target = getattr(o, "target", None)
        if target is None:
            return False
        try:
            targets = self._hidden_enemy_sweep_targets()
        except Exception:
            return False
        return any(target is t for t in targets)

    def _sweep_detector_units(self):
        """Mobile detector units usable for a sweep.

        Only units that can actually move are useful: a static radar tower
        covers a fixed spot and cannot be redeployed to hunt.
        """
        units = getattr(self, "_detector_units", None)
        if units is None:
            units = [u for u in getattr(self, "units", ()) or ()
                     if getattr(u, "is_a_detector", False)]
            self._detector_units = units
        result = []
        for u in units:
            if getattr(u, "is_inside", False):
                continue
            if getattr(u, "speed", 0) <= 0:
                continue
            if getattr(u, "airground_type", "ground") == "water":
                continue
            result.append(u)
        return result

    def _own_start_square(self):
        """The square this player started on."""
        world = getattr(self, "world", None)
        starts = list(getattr(world, "starting_squares", ()) or ())
        number = getattr(self, "number", None)
        try:
            index = (number - 1) if number is not None else 0
            if 0 <= index < len(starts):
                square = getattr(world, "grid", {}).get(starts[index])
                if square is not None:
                    return square
        except Exception:
            pass
        try:
            return self._default_start_place()
        except Exception:
            return None

    def _hidden_enemy_base_squares(self):
        """The squares where the invisible base most likely stands.

        Priority order:

        1. squares where a detector already revealed an invisible building;
        2. the permanent "suspicious base location" table;
        3. the enemy starting squares (the invisible hatchery stands on the
           enemy start square in crazyMod).

        The AI's own start square is excluded: reaching it proves nothing.
        """
        result = []
        seen = set()

        def _add(place):
            place = self._world_place_for_pathfinding(place)
            if place is None:
                return
            key = id(place)
            if key in seen:
                return
            seen.add(key)
            result.append(place)

        try:
            for b in self._hidden_building_notes_alive():
                _add(getattr(b, "place", None))
        except Exception:
            pass
        try:
            for p in self._hidden_base_suspect_places():
                _add(p)
        except Exception:
            pass
        world = getattr(self, "world", None)
        grid = getattr(world, "grid", {}) or {}
        own = self._own_start_square()
        try:
            for name in list(getattr(world, "starting_squares", ()) or ()):
                square = grid.get(name)
                if square is None or square is own:
                    continue
                _add(square)
        except Exception:
            pass
        return result

    def _detector_reaches_base(self, detector, bases):
        """True when *detector* can safely reach one of the *bases* squares.

        暴雪等价机制：暴雪只把**真的能到位**的侦察单位派去侦察。crazyMod
        的 z5 地图上，地面通路 (2,0 → 2,1 → 1,1 → 1,2 → 0,2 → 0,1 → 0,0)
        要穿过 1,2 的中立攻城炮阵地，一发 14000 伤害就能打死
        ``capteur_mobile``（hp_max 8）；空中通路 (2,0 → 1,0 → 0,0) 完全没有
        威胁。地面探测器永远走不到隐形基地 —— 只有空中探测器能。

        When no base square is known yet, every detector counts (there is
        nothing to reach yet).
        """
        if not bases:
            return True
        origin = getattr(detector, "place", None)
        for base in bases:
            if origin is base:
                return True
            if self._detector_route_is_safe(detector, base):
                return True
        return False

    def _dedicated_detector_units(self):
        """The AI's usable scout squad.

        A detector only counts when it can actually **reach** the suspected
        invisible base.  crazyMod's ``priest`` carries ``is_a_detector 1``
        but is a slow ground fighter whose only route to the enemy base
        crosses the catapult battery — it can never find the hatchery, so
        it must not satisfy the squad requirement.
        """
        bases = self._hidden_enemy_base_squares()
        return [
            u for u in self._sweep_detector_units()
            if self._detector_reaches_base(u, bases)
        ]

    def _detector_type_reaches_base(self, type_name, bases):
        """Same question, but for a detector *type* the AI could build.

        The path is computed from the AI's own base square, using the
        type's movement plane.
        """
        if not bases:
            return True
        plane = self._detector_type_plane(type_name)
        origin = self._own_start_square()
        if origin is None:
            return True
        for base in bases:
            try:
                path = origin.shortest_path_to(
                    base, self, plane=plane, places=True
                ) or []
            except Exception:
                return False
            safe = True
            for p in path:
                try:
                    if self.square_is_dangerous(p):
                        safe = False
                        break
                except Exception:
                    continue
            if safe:
                return True
        return False

    def _mobile_detector_candidates(self):
        """Unit types that could be fielded as a mobile detector.

        A mobile detector is a unit that

        * carries ``is_a_detector`` (it can reveal invisible enemies),
        * is not a building (it must be able to move),
        * can actually move (``speed`` > 0), and
        * has a maker, so it can be produced at all.

        The list is cached: the rules never change during a match.
        """
        cached = getattr(self, "_mobile_detector_candidates_cache", None)
        if cached is not None:
            return cached
        candidates = []
        try:
            class_names = list(getattr(rules, "classes", ()) or ())
        except Exception:
            class_names = []
        for name in class_names:
            try:
                cls = rules.unit_class(name)
                if cls is None:
                    continue
                if not rules.class_rules_attr(cls, "is_a_detector", 0):
                    continue
                if rules.class_rules_attr(cls, "is_a_building", False):
                    continue
                if not rules.class_rules_attr(cls, "speed", 0):
                    continue
                makers = rules.get_makers(name)
                if not makers:
                    continue
                candidates.append((name, tuple(makers)))
            except Exception:
                continue
        candidates.sort()
        self._mobile_detector_candidates_cache = candidates
        return candidates

    def _detector_type_plane(self, type_name):
        """The movement plane of a detector *type* ("ground" / "air")."""
        try:
            cls = rules.unit_class(type_name)
        except Exception:
            cls = None
        if cls is None:
            return "ground"
        plane = rules.class_rules_attr(cls, "airground_type", "ground")
        return plane or "ground"

    def _detector_type_is_air(self, type_name):
        return self._detector_type_plane(type_name) == "air"

    def _mobile_detector_candidates_ordered(self):
        """Detector types to build, best first.

        暴雪等价机制：暴雪的 AI 会按**用途**挑侦察单位 —— 地面被敌军
        封锁时改用空中侦察（Observer / Raven 可以飞过地面部队）。

        crazyMod 的 z5 地图上，从机器人基地 (2,0) 到虫族基地 (0,0) 的
        唯一地面通路要穿过 1,2 —— 那里驻扎着 120 人的中立军队和 20 门
        攻城炮（一发 14000 伤害）。空中通路 (2,0 → 1,0 → 0,0) 完全
        无阻。所以当**地面**探测器无法安全抵达目标时，必须优先造
        **空中**探测器，否则隐形基地永远找不到。

        The ordering is:

        1. types that can actually reach the suspected base, first;
        2. air detectors before ground ones — they can bypass a ground
           kill zone entirely;
        3. alphabetical, to stay deterministic.
        """
        candidates = list(self._mobile_detector_candidates())
        bases = self._hidden_enemy_base_squares()

        def _key(item):
            name = item[0]
            try:
                reachable = 1 if self._detector_type_reaches_base(name, bases) else 0
            except Exception:
                reachable = 0
            is_air = 1 if self._detector_type_is_air(name) else 0
            return (-reachable, -is_air, name)

        candidates.sort(key=_key)
        return candidates

    def _ensure_mobile_detector(self):
        """Make sure the AI fields at least one mobile detector.

        The mod's own build script may never ask for a detector (crazyMod's
        robot script only builds the static ``tour_radar``), so the AI has
        to be able to field one on its own.  Without a mobile detector the
        hidden-enemy sweep cannot happen at all and the match deadlocks.

        Two detectors are kept when possible: the sweep sends them to
        different squares, and a single detector that dies (or walks into an
        enemy base) would leave the hidden enemy unfindable again.

        暴雪等价机制：AI 不会因为"造不出探测器"就放弃。暴雪在这种情况下
        会**先把前置建筑补齐**（crazyMod 的 ``capteur_mobile`` 需要
        ``modulateur_de_signal``，而机器人的 build 脚本从不造它 —— 于是
        训练指令被静默拒绝，AI 永远只有一个探测器，而且那个探测器一死
        就再也找不到隐形的敌方基地）。所以这里在训练之前先检查
        ``requirements``，缺什么就先造什么。

        Returns True when a detector is already owned or has just been
        ordered.
        """
        # A *generic* unit that merely carries the detector flag (crazyMod's
        # ``priest``) is not a scout squad: it fights, it does not scout, and
        # counting it here would stop the AI from ever building a real
        # detector.  The real test is reachability: a detector that cannot
        # get to the suspected base is useless no matter what it is.
        if self._dedicated_detector_units():
            return True
        for name, makers in self._mobile_detector_candidates_ordered():
            # Only types whose factory we already own can be trained right
            # away; for the others we ask the regular AI machinery to build
            # the factory first (it handles the requirements chain).
            owned_makers = [m for m in makers if self.nb(m) > 0]
            if not owned_makers:
                continue
            try:
                cls = rules.unit_class(name)
            except Exception:
                cls = None
            if cls is None:
                continue
            # The training order is silently rejected when the *type's*
            # requirements are not met (``TrainOrder.is_allowed`` checks
            # ``player.has_all(type.requirements)``).  Build the missing
            # prerequisites first, otherwise the order is a no-op and the
            # AI silently ends up with no detector at all.
            if not self._ensure_detector_prerequisites(cls):
                continue
            host = find_train_host(self, list(owned_makers), name)
            if host is None:
                # Every factory is busy: try the regular path, which may
                # still find a free slot later on.
                continue
            try:
                if not self.gather(cls.cost, cls.population_cost):
                    continue
            except Exception:
                continue
            try:
                host.take_order(["train", name])
            except Exception:
                continue
            self._invalidate_play_derived_counts()
            return True
        return False

    # How long a plan line may be stuck before the AI stops waiting for it
    # and keeps producing with the buildings it already owns.
    #
    # crazyMod's robot script reaches ``get 28 canon_plasma``, whose
    # requirement chain (canon_plasma -> accelerateur_de_particules ->
    # supercalculateur) takes ~215 s to upgrade.  During that whole window
    # the plan produced *nothing*: 30 workers stood idle and 2 M gold sat in
    # the bank, because the only ``get`` token was unreachable.
    #
    # Blizzard's AI never idles like this.  When the scripted build order
    # cannot advance, it keeps its factories running on whatever they can
    # already make (the "extra production" behaviour of the StarCraft AI).
    _fallback_train_stall_seconds = 45

    def _plan_line_stalled_seconds(self):
        """Seconds the plan has been sitting on its current line.

        ``_previous_linechange`` is refreshed every tick while the watchdog
        decides the line is "still completable" (see
        ``_watchdog_should_wait``).  That is the right behaviour for the
        watchdog -- the line must not be skipped -- but it makes the timer
        useless for the fallback production: on AoE2 jl3 the AI sat on
        ``get 6 militia`` for the whole game while banking food for the
        500-food feudal click, and the fallback never fired once because
        the timer was reset 1000 times a minute.

        So the fallback uses its own clock: it counts the time since the
        plan line last made *progress* (the line index changed, or the
        line's satisfied quota grew).
        """
        previous = getattr(self, "_previous_linechange", None)
        if previous is None:
            return 0
        try:
            return max(0, (self.world.time - previous) // 1000)
        except Exception:
            return 0

    def _plan_progress_stall_seconds(self):
        """Seconds since the current plan line last made progress.

        "Progress" means: the plan advanced to another line, or the
        current line's owned+in-production count for one of its tokens
        grew.  A line that is waiting for an age-up or an unaffordable
        token makes no progress at all, so this clock keeps running.
        """
        now = getattr(getattr(self, "world", None), "time", None)
        if now is None:
            return 0
        state = getattr(self, "_plan_progress_state", None)
        try:
            line = self._plan[self._line_nb]
        except Exception:
            return 0
        quota = self._plan_line_quota_signature(line)
        signature = (self._line_nb, quota)
        if state is None or state.get("signature") != signature:
            self._plan_progress_state = {
                "signature": signature,
                "since": now,
            }
            return 0
        return max(0, (now - state.get("since", now)) // 1000)

    def _plan_line_quota_signature(self, line):
        """Stable digest of how much of the current plan line is satisfied."""
        if not isinstance(line, str) or not line.startswith("get "):
            return ()
        out = []
        for token in str(line).split()[1:]:
            if token.isdigit():
                continue
            try:
                name = self.equivalent(token)
            except Exception:
                name = token
            try:
                have = self.nb(name) + self.future_nb(name)
            except Exception:
                have = 0
            out.append((name, have))
        return tuple(out)

    def _plan_line_is_stalled_get(self):
        """True when the current plan row is a ``get`` line that is stuck."""
        try:
            line = self._plan[self._line_nb]
        except Exception:
            return False
        if not isinstance(line, str) or not line.startswith("get "):
            return False
        threshold = int(self._fallback_train_stall_seconds or 0)
        if threshold <= 0:
            return False
        return self._plan_progress_stall_seconds() >= threshold

    def _fallback_train_army_when_plan_stalled(self):
        """Keep producing while the plan's ``get`` line cannot be completed.

        The scripted build order is a *wish list*.  When one of its tokens
        is unreachable (a missing requirement building that is still being
        upgraded, a tech that will not come, a building that cannot be
        placed) the whole line stalls and the AI produces nothing at all:
        no soldiers, no detectors, no pressure on the enemy.

        Blizzard's AI does not behave that way.  Its factories keep running
        on what they can already build, so the army keeps growing while the
        tech chain finishes.  This is the "extra production" behaviour of
        the StarCraft AI.

        So: when the plan has been stuck on the same ``get`` line for
        ``_fallback_train_stall_seconds`` and the AI owns an operable
        production building with a free slot, train one affordable army
        unit from it.

        Returns True when a unit was ordered.
        """
        if not self._plan_line_is_stalled_get():
            return False
        # Never fight the plan: if the plan's own token is trainable right
        # now, the regular path already ordered it.
        candidates = self._fallback_army_train_candidates()
        if not candidates:
            return False
        # Food reserved for a pending age-up must not be spent on extra
        # soldiers: the 500-food feudal click is the gate for the first
        # *real* wave, and one militia (50 food) is 10 % of it.  The plan
        # itself defers the same token for exactly this reason
        # (``_defer_plan_get_token`` with ``saving_for_feudal``).
        saving_food = False
        try:
            saving_food = bool(self._saving_food_for_age())
        except Exception:
            saving_food = False
        for name, host in candidates:
            cls = rules.unit_class(name)
            if cls is None:
                continue
            cost = getattr(cls, "cost", None) or ()
            if saving_food and len(cost) > 2 and cost[2]:
                # The unit eats into the food bank: only allow it when the
                # bank already covers the age-up *plus* this unit.
                try:
                    age_cost = self._pending_age_up_food_cost()
                except Exception:
                    age_cost = 0
                if age_cost:
                    res = getattr(self, "resources", None) or ()
                    food = res[2] if len(res) > 2 else 0
                    if food < age_cost + cost[2]:
                        continue
            try:
                if self.missing_resources(cost):
                    continue
            except Exception:
                continue
            # NOTE: do **not** call ``gather()`` here.  ``gather`` is the
            # eco routine: it re-assigns workers to resources and its
            # target choice walks perception sets, whose iteration order
            # depends on object addresses.  Calling it from the fallback
            # would perturb the economy in a non-reproducible way (the
            # same seed then produced different matches from run to run).
            # The fallback only *trains*: affordability is all it needs.
            try:
                host.take_order(["train", name])
            except Exception:
                continue
            self._invalidate_play_derived_counts()
            return True
        return False

    def _fallback_army_train_candidates(self):
        """Army units the owned, idle production buildings can train now.

        Returns a list of ``(type_name, host_building)`` pairs, best first.

        The plan's own tokens are deliberately *not* preferred here.  The
        unit the plan asks for is often the one that dies the fastest (the
        scripted ``get 20 tireur_laser`` kept losing its units to the
        enemy), so reinforcing it would just burn the money.  The cheapest
        unit the AI can field is the one that keeps the army alive while
        the tech chain finishes.

        Determinism note: the choice must be **stable across runs**.
        Several factories can train the same unit, and which of them is
        idle depends on the battle that is already happening — which is
        itself only reproducible up to the engine's object-address
        ordering.  Picking "the first idle factory that can train the
        cheapest unit" therefore flipped between runs and the match ended
        up 600 s apart for the same seed.

        So the fallback must not depend on *which* factory is free.  It
        only asks for **one** unit from **one** factory; the cheapest
        unit is what matters, and the factory is irrelevant to the
        outcome.  To keep the decision reproducible, the candidates are
        sorted by unit name only, and the first idle factory able to
        train that unit is used.
        """
        # unit name -> set of factories that can train it
        makers_of = {}
        for u in getattr(self, "units", ()) or ():
            if not getattr(u, "is_a_building", False):
                continue
            if getattr(u, "place", None) is None:
                continue
            if not building_can_operate(u):
                continue
            for raw in effective_can_train(u) or ():
                name = (
                    self.equivalent(raw)
                    if callable(getattr(self, "equivalent", None))
                    else raw
                )
                if not name:
                    continue
                cls = rules.unit_class(name)
                if cls is None:
                    continue
                # The unit's own requirements must already be met, otherwise
                # the train order is silently rejected (see
                # ``TrainOrder.is_allowed``).
                try:
                    if not self.has_all(
                        tuple(getattr(cls, "requirements", ()) or ())
                    ):
                        continue
                except Exception:
                    continue
                if not self._token_is_army_for_inject(name):
                    continue
                makers_of.setdefault(name, []).append(u)

        # Prefer the cheapest unit the AI can actually field, so the
        # fallback keeps producing even when the money is nearly gone.
        def _key(name):
            cls = rules.unit_class(name)
            cost = getattr(cls, "cost", None) or ()
            gold = cost[0] if cost else 0
            try:
                threat = getattr(cls, "rdg", 0) + getattr(cls, "mdg", 0)
            except Exception:
                threat = 0
            return (gold, -threat, name)

        result = []
        for name in sorted(makers_of, key=_key):
            hosts = [
                u
                for u in makers_of[name]
                if not u.orders  # idle factory only
            ]
            if not hosts:
                continue
            # Lowest id first: the unit id is assigned in creation order and
            # is stable across runs, unlike the object address.
            hosts.sort(key=lambda u: getattr(u, "id", 0) or 0)
            result.append((name, hosts[0]))
        return result

    # ------------------------------------------------------------------
    # Multi-queue reinforcement (多线补兵)
    # ------------------------------------------------------------------

    def _owned_production_hosts(self):
        """The AI's operable production buildings, in a stable order.

        "Production building" is *not* a type name: it is any building
        that lists at least one trainable unit.  A mod's barracks, a
        StarCraft factory and a CrazyMod garage are all found the same
        way, through ``effective_can_train``.

        The order is by unit id, which is stable across runs (unlike the
        object address), so the dispatch is reproducible.
        """
        hosts = []
        for u in getattr(self, "units", ()) or ():
            if not getattr(u, "is_a_building", False):
                continue
            if getattr(u, "place", None) is None:
                continue
            if not building_can_operate(u):
                continue
            try:
                trainable = effective_can_train(u)
            except Exception:
                trainable = ()
            if not trainable:
                continue
            hosts.append(u)
        hosts.sort(key=lambda u: getattr(u, "id", 0) or 0)
        return hosts

    def _host_train_load(self, host):
        """How many units *host* has already produced for the AI.

        The load is what makes the AI spread its production: the
        building that has trained the fewest units gets the next order.

        The engine does not keep a "created by" back-pointer, so the
        AI counts the orders it gave to each host itself.  The tally
        lives on the Computer and is therefore stable across turns and
        reproducible across runs.
        """
        tally = getattr(self, "_ai_trained_by_host", None)
        if tally is None:
            tally = {}
            self._ai_trained_by_host = tally
        key = getattr(host, "id", None)
        count = int(tally.get(key, 0) or 0)
        # The units that are already in the queue count too.
        return count + _ai_economy.production_queue_depth(host)

    def _record_host_order(self, host):
        """Remember that the AI gave one more order to *host*."""
        tally = getattr(self, "_ai_trained_by_host", None)
        if tally is None:
            tally = {}
            self._ai_trained_by_host = tally
        key = getattr(host, "id", None)
        tally[key] = int(tally.get(key, 0) or 0) + 1

    def _train_on_extra_queue(self, type_name, host, cost):
        """Order one unit from *host*.

        ``TrainOrder`` pays the resources itself when the order is
        queued, and it refuses the order when the treasury is short, so
        the AI checks the cost *before* ordering: the plan's money
        reserve is not spent by accident.

        The food that the age-up needs is protected the same way the
        stalled-plan fallback protects it: a soldier that eats into the
        500-food bank delays the first real wave, and the age-up gates
        everything else.

        Returns True when the order was really queued.  The engine may
        refuse it (no space on the square, not enough population, a
        requirement that is not met), and a refused order must not be
        counted as production.
        """
        try:
            if self.missing_resources(cost):
                return False
        except Exception:
            return False
        if not self._extra_queue_may_spend_food(cost):
            return False
        before = _ai_economy.production_queue_depth(host)
        try:
            host.take_order(["train", type_name])
        except Exception:
            return False
        after = _ai_economy.production_queue_depth(host)
        if after <= before:
            # The order was refused by the engine.
            return False
        self._record_host_order(host)
        self._invalidate_play_derived_counts()
        return True

    def _extra_queue_may_spend_food(self, cost):
        """True when the extra queue may spend this much food.

        The food that is being saved for the age-up must not be spent
        on extra soldiers: the 500-food feudal click is the gate for
        the first *real* wave, and one militia (50 food) is 10 % of it.
        The unit is only allowed when the bank already covers the
        age-up *plus* this unit.
        """
        try:
            saving_food = bool(self._saving_food_for_age())
        except Exception:
            saving_food = False
        if not saving_food:
            return True
        food_cost = cost[2] if len(cost) > 2 else 0
        if not food_cost:
            return True
        try:
            age_cost = self._pending_age_up_food_cost()
        except Exception:
            age_cost = 0
        if not age_cost:
            return True
        res = getattr(self, "resources", None) or ()
        food = res[2] if len(res) > 2 else 0
        return food >= age_cost + food_cost

    def _multi_queue_wanted_army_types(self):
        """The army units the current plan still wants, with their quota.

        The plan's ``get`` line is the AI's wish list: ``get 6 militia``
        means "six militiamen".  The regular path trains them through a
        *single* host, one unit per turn, so a second barracks stands
        idle while the first one grinds.

        This method returns the tokens of the current line that are
        still missing, as ``(type_name, missing_count)`` pairs.  The
        quota is the *plan's* quota, so the multi-queue never builds
        more than the plan asked for.

        When the plan wants no soldier (the line is satisfied, or it is
        not a ``get`` line), nothing is returned: the multi-queue only
        decides *where* the plan's units are trained, never *what* the
        AI builds.
        """
        pairs = []
        try:
            line = self._plan[self._line_nb]
        except Exception:
            line = ""
        if not (isinstance(line, str) and line.startswith("get ")):
            return pairs
        try:
            for count, token in parse_get_pairs(line.split()[1:]):
                if rules.unit_class(token) is None:
                    continue
                name = (
                    self.equivalent(token)
                    if callable(getattr(self, "equivalent", None))
                    else token
                )
                if not name or not self._token_is_army_for_inject(name):
                    continue
                try:
                    have = self.future_nb(name)
                except Exception:
                    have = 0
                missing = max(0, int(count) - int(have or 0))
                if missing:
                    pairs.append((name, missing))
        except Exception:
            return []
        return pairs

    def _hosts_that_can_train(self, type_name, hosts):
        """The idle hosts that can train *type_name* right now.

        The unit type is compared through ``equivalent``, because a mod
        may name its soldier ``militia`` while the building lists the
        civ skin (``portuguese_militia``).
        """
        result = []
        for host in hosts:
            try:
                trainable = effective_can_train(host)
            except Exception:
                trainable = ()
            names = set(trainable or ())
            mapped = set()
            for name in names:
                mapped.add(name)
                if callable(getattr(self, "equivalent", None)):
                    try:
                        mapped.add(self.equivalent(name))
                    except Exception:
                        pass
            if type_name in mapped:
                result.append(host)
        return result

    def _maintain_multi_queue_production(self):
        """Keep several production buildings busy at the same time.

        The AI used to train through a *single* host: the first factory
        that could build the unit got the order, and every other
        factory stood idle.  With two barracks that means half the
        production capacity is wasted, and the army grows at half the
        speed the player expects.

        This method opens a second, third, ... queue -- one per owned
        production building -- for the difficulties that are allowed to
        do so.  It is deliberately *rules-driven*:

        * the buildings are found through ``effective_can_train``, not
          by type name;
        * the units are the ones the *plan* asks for, and the plan's
          quota is respected, so the AI never builds more than the
          build order wanted;
        * the cost comes from the rules, so a mod's own economy is
          respected.

        The behaviour degrades gracefully: a mod with one production
        building behaves exactly like before, and a mod whose
        buildings train nothing the AI wants is simply not used.
        """
        ai_type = getattr(self, "AI_type", None)
        if not _ai_economy.should_open_extra_queue(ai_type):
            return False
        all_hosts = self._owned_production_hosts()
        if len(all_hosts) < 2:
            # Only one production building: there is no second queue to
            # open.  The regular plan path already uses it.
            return False
        # The hosts that may take an order *now*: only the idle ones.
        # A building that is already training is left alone, so the AI
        # spreads over its factories instead of stacking ten orders on
        # the first one.
        idle_hosts = [
            host for host in all_hosts if not _ai_economy.production_queue_depth(host)
        ]
        if not idle_hosts:
            return False
        wanted = self._multi_queue_wanted_army_types()
        if not wanted:
            return False
        # ``limit`` is how many *extra* queues this difficulty may open,
        # on top of the one the regular plan path always uses.  The
        # buildings that are already busy are not available any more,
        # so the budget is clamped by the idle ones.
        limit = _ai_economy.multi_queue_limit(ai_type)
        budget = min(limit, len(idle_hosts))
        if budget <= 0:
            return False
        # The *least loaded* building gets the order first, so the
        # production is balanced instead of always hitting the first
        # factory.  The id is the tie-breaker: it is stable across runs.
        loads = [(self._host_train_load(host), host) for host in idle_hosts]
        loads.sort(key=lambda item: (item[0], getattr(item[1], "id", 0) or 0))
        used = set()
        ordered = False
        for type_name, missing in wanted:
            remaining = int(missing)
            capable = self._hosts_that_can_train(type_name, idle_hosts)
            if not capable:
                continue
            cls = rules.unit_class(type_name)
            if cls is None:
                continue
            cost = tuple(getattr(cls, "cost", None) or ())
            for _load, host in loads:
                if remaining <= 0 or budget <= 0:
                    break
                if host in used:
                    continue
                if host not in capable:
                    continue
                if self._train_on_extra_queue(type_name, host, cost):
                    ordered = True
                    remaining -= 1
                    budget -= 1
                    used.add(host)
        return ordered

    def _ensure_detector_prerequisites(self, detector_cls):
        """Make sure the *type requirements* of a detector type are met.

        ``TrainOrder.is_allowed`` checks ``player.has_all(type.requirements)``
        and silently refuses the order otherwise.  In crazyMod the robot
        faction's build script never builds ``modulateur_de_signal``, which
        ``capteur_mobile`` requires — so every attempt to train a mobile
        detector was a silent no-op, and the AI ended up with **zero**
        detectors after its first one died.  That is exactly the deadlock
        this whole sweep machinery exists to prevent.

        Blizzard's AI behaves the same way in spirit: it will spend
        resources on the tech/building chain that unlocks the unit it needs
        (e.g. building the Tech Lab before the Cloaking Field), rather than
        silently doing nothing.

        Returns True when all requirements are satisfied (or are being
        satisfied right now).
        """
        try:
            reqs = tuple(getattr(detector_cls, "requirements", ()) or ())
        except Exception:
            return True
        if not reqs:
            return True
        try:
            if self.has_all(reqs):
                return True
        except Exception:
            return True
        # Ask the regular AI machinery for the missing prerequisites.  It
        # handles the requirements chain (and will build the buildings with
        # the workers).
        for r in reqs:
            if self.has(r):
                continue
            try:
                if not self._get(1, r):
                    # The prerequisite is not obtainable (no maker) — do not
                    # block the whole detector search on it.
                    continue
            except Exception:
                continue
        try:
            return self.has_all(reqs) or self.future_nb(list(reqs)) > 0
        except Exception:
            return True

    def _ensure_missing_requirement_buildings(self):
        """Build the requirement buildings the current plan line is missing.

        A ``get`` token can be unreachable because one of the *type
        requirements* is not satisfied.  ``_get_requirements`` already
        requests the missing building, but only when the plan line is
        reached -- and only for the token currently being asked for.  The
        problem is that the AI can sit on a plan line for minutes while the
        requirement chain is still being upgraded, and in that window it
        produces nothing at all.

        On crazyMod z5 the robot's ``get 28 canon_plasma`` needs
        ``accelerateur_de_particules``, which needs ``supercalculateur`` —
        an *upgrade* of ``calculateur`` that takes ~215 s.  The plan was
        therefore blocked for 1300+ s of a 1500 s game while 30 workers
        stood idle and 2 M gold sat unused.

        This proactively walks the requirement chain of the current plan
        tokens and asks for the missing buildings, so the chain is built in
        parallel with whatever else the plan is doing instead of starting
        only when the plan reaches that token.

        Returns True when something was requested.
        """
        if not self._plan:
            return False
        try:
            line = self._plan[self._line_nb]
        except Exception:
            return False
        if not isinstance(line, str) or not line.startswith("get "):
            return False
        requested = False
        for name in self._plan_line_requirement_buildings(line):
            if self.has(name):
                continue
            try:
                if self.future_nb(name) > 0:
                    # Already being built / upgraded.
                    continue
            except Exception:
                continue
            if not self._requirement_building_is_buildable(name):
                continue
            before = self._total_pending_order_count()
            try:
                self._get(1, name)
            except Exception:
                continue
            if self._total_pending_order_count() > before:
                requested = True
                # The chain is built bottom-up: the next requirement of
                # this building can only be started once this one is done,
                # so one request per line is enough.
                break
        return requested

    def _total_pending_order_count(self):
        """Number of orders currently queued on all of the AI's units."""
        total = 0
        for u in getattr(self, "units", ()) or ():
            total += len(getattr(u, "orders", None) or ())
        return total

    def _plan_line_requirement_buildings(self, line):
        """Requirement buildings the tokens of ``line`` still need.

        The chain is walked **recursively**: ``canon_plasma`` needs
        ``accelerateur_de_particules``, which needs ``supercalculateur``,
        which is an upgrade of ``calculateur``, which needs ``garage``.
        Only the first level is ever reached by the plan itself, so without
        the recursion the AI would never notice that the whole chain has
        to be built before the token can be produced.

        Returns the names of the missing buildings, nearest to the token
        first (so the chain is built bottom-up).
        """
        from .worldrequirements import (
            ANY_BUILDINGS,
            parse_requirement_clauses,
        )

        wanted = []
        seen = set()

        def _walk(name, depth):
            if depth > 6 or name in seen:
                return
            seen.add(name)
            cls = rules.unit_class(name)
            if cls is None:
                return
            reqs = tuple(getattr(cls, "requirements", ()) or ())
            for clause in parse_requirement_clauses(reqs):
                if clause[0] == ANY_BUILDINGS:
                    continue
                req_name = clause[1]
                if req_name in seen:
                    continue
                req_cls = rules.unit_class(req_name)
                if req_cls is None:
                    continue
                if not getattr(req_cls, "is_a_building", False):
                    # A phase or a tech requirement — not a building to build.
                    continue
                _walk(req_name, depth + 1)
                if req_name not in wanted:
                    wanted.append(req_name)

        for token in str(line).split()[1:]:
            if token.isdigit():
                continue
            try:
                name = self.equivalent(token)
            except Exception:
                name = token
            if name in seen:
                continue
            _walk(name, 0)
        return wanted

    def _requirement_building_is_buildable(self, name):
        """True when the AI can actually build the requirement building."""
        cls = rules.unit_class(name)
        if cls is None:
            return False
        if not getattr(cls, "is_a_building", False):
            return False
        # The AI needs a maker it can use: either it already owns one, or a
        # worker can build it.
        makers = rules.get_makers(name) or ()
        if not makers:
            return False
        buildable = self._worker_buildable_type_names()
        for maker in makers:
            if self.nb(maker) > 0:
                return True
            if maker in buildable:
                return True
        return False

    def _ensure_detector_squad(self):
        """Keep at least two mobile detectors alive.

        One detector is not enough: the sweep assigns a different square to
        every detector, so a single one covers a single corner of the map,
        and if it dies the hidden enemy becomes unfindable again.  A second
        detector doubles the searched area and survives the first loss.

        Only detectors that can actually **reach** the suspected base count
        here: a generic fighter that happens to carry the detector flag
        (crazyMod's ``priest``) cannot reach the invisible hatchery, so it
        must not satisfy the squad requirement — otherwise the AI would
        never build a real detector and the match would deadlock.
        """
        if len(self._dedicated_detector_units()) >= 2:
            return True
        # Do not spam the factory: only order when nothing is in training.
        return self._ensure_mobile_detector()

    def _hidden_enemy_sweep_targets(self):
        """Where the detectors should look for the hidden enemy."""
        targets = []
        seen = set()

        def _add(place):
            place = self._world_place_for_pathfinding(place)
            if place is None:
                return
            key = id(place)
            if key in seen:
                return
            seen.add(key)
            targets.append(place)

        # 0) Squares where a detector already revealed a hidden building:
        #    the AI knows the hatchery is there, so a detector should stay
        #    close to it (a detector standing next to it keeps it revealed).
        try:
            for b in self._hidden_building_notes_alive():
                _add(getattr(b, "place", None))
        except Exception:
            pass

        # 0b) Squares where an invisible enemy building was EVER detected.
        #     暴雪等价机制：这张"可疑基地位置"表是**永久**的 —— 敌人会在
        #     原地重建隐形建筑（crazyMod 的 Zerg 就在同一格重建 couveuse →
        #     pouponniere → laboratoire_larvaire）。如果 AI 拆完第一栋就
        #     忘了这个格子，重建出来的隐形基地就永远找不回来了。
        try:
            for p in self._hidden_base_suspect_places():
                _add(p)
        except Exception:
            pass

        # 1) Where the enemy was last seen (memory) — the invisible hatchery
        #    usually stands where the rest of the base was.
        try:
            for o in getattr(self, "memory", ()) or ():
                if not self.is_an_enemy(o):
                    continue
                _add(getattr(o, "place", None))
                if len(targets) >= 8:
                    break
        except Exception:
            pass

        # 2) Enemy starting squares that were never observed.
        try:
            for s in self.unknown_starting_squares:
                _add(s)
                if len(targets) >= 12:
                    break
        except Exception:
            pass

        # 3) Squares the AI already wants to watch.
        try:
            for s in self.squares_to_watch:
                _add(s)
                if len(targets) >= 16:
                    break
        except Exception:
            pass

        # 4) Every enemy starting square, even the ones the AI already
        #    observed.  The invisible hatchery usually stands next to the
        #    other base buildings, so the start square itself is a good
        #    place to look — but by the time the sweep runs the AI has
        #    usually already seen the start square, so it would be filtered
        #    out by ``unknown_starting_squares``.
        try:
            for name in list(getattr(self.world, "starting_squares", ()) or ()):
                square = getattr(self.world, "grid", {}).get(name)
                if square is None:
                    continue
                _add(square)
                if len(targets) >= 24:
                    break
        except Exception:
            pass

        return self._filter_sweep_targets_for_survival(targets)

    def _filter_sweep_targets_for_survival(self, targets):
        """Drop sweep targets that would kill the detector on the way.

        暴雪等价机制：SC2 的 AI 从不把 Observer / Raven 送进它自己都打不过
        的敌军堆里 —— 侦察单位是**脆弱**的（Observer 只有 25 HP），AI 会
        先派地面部队清场，或者干脆绕开那支敌军。

        crazyMod ``z5`` 的实测数据：

        * sq ``1,2`` 有一支 120 人的中立大军，其中 20 座 ``catapult``
          （单发 14000 伤害）。
        * 机器人的 ``capteur_mobile`` 只有 ``hp_max 8`` —— 进城枪火
          射程就是一击秒杀。
        * 结果：AI 每 120 秒造一批探测器（每次 6 个），全部在 sq
          ``1,1`` / ``1,2`` 被秒掉，t=840s 已经白造了 **54 个**探测器
          （43 万金币），而且**从来没有一个活着报告过敌情**。

        危险不只在**终点**：sq ``1,1`` 也在攻城车的射程内，而从机器人
        基地 ``2,0`` 到敌方基地 ``0,0`` 的**地面路线**必然经过它。
        所以过滤必须看**整条路径**，不只是目标格 —— 探测器死在半路上
        （实测 t=658s 死在 ``1,1``，指令是 ``go 2``）。

        目标格本身是敌军的火力范围时，探测器不能去。把它去掉，
        探测器就会去别的格扫荡；等主力部队清掉那支敌军，AI 还会
        重新把这一格列进"可疑位置"表（``_hidden_base_suspects`` 是永久的），
        所以隐形基地最终仍然会被找到。
        """
        if not targets:
            return []
        result = []
        for place in targets:
            try:
                if self.square_is_dangerous(place):
                    # 目标格本身在敌方火力范围内：探测器走进去就是送死。
                    continue
            except Exception:
                pass
            result.append(place)
        # 全部目标都危险时，退回原列表 —— 宁可损失探测器，也不能
        # 永远找不到隐形基地（那会让比赛直接死锁）。
        return result or list(targets)

    def _detector_route_is_safe(self, detector, place):
        """True when the detector can reach ``place`` without crossing fire.

        The detector is fragile (``capteur_mobile`` has ``hp_max 8`` and the
        ``catapults`` of the neutral army at sq ``1,2`` deal 14000 damage per
        shot), so a route that crosses a square under enemy fire kills the
        detector.  In that case the AI must wait until the army has cleared
        that square, or find another way in.
        """
        try:
            path = self._unit_path(detector, place, places=True) or []
        except Exception:
            # Unknown route: assume it is fine (never block the sweep
            # entirely because the pathfinder hiccupped).
            return True
        for p in path:
            try:
                if self.square_is_dangerous(p):
                    return False
            except Exception:
                continue
        return True

    def _sweep_assignment_for(self, detector, targets):
        """The square this detector is responsible for sweeping.

        The assignment is *stable*: it is remembered between turns.  Without
        that, the candidate list is rebuilt every turn from the AI's memory
        (whose iteration order changes as the memory set grows and shrinks),
        and the detectors get reassigned from one square to another before
        they can arrive — they oscillate in the middle of the map and never
        detect anything.

        Every detector gets a *different* square, so a squad of detectors
        covers several corners of the map at once instead of all walking to
        the same spot.

        暴雪等价机制：只有**走得到**的目标才算数。crazyMod 的 z5 地图上，
        地面探测器永远无法安全抵达虫族基地 (0,0)（唯一地面通路要穿过
        1,2 的攻城炮阵地），而空中探测器 (drone) 可以。如果把 0,0 分给
        走不到的地面探测器，隐形基地就永远不会被发现 —— 所以这里优先
        分配该探测器**能够安全抵达**的目标。
        """
        assignments = getattr(self, "_sweep_assignments", None)
        if assignments is None:
            assignments = {}
            self._sweep_assignments = assignments

        key = id(detector)
        current = assignments.get(key)
        # Keep the previous assignment as long as it is still a valid target.
        if current is not None:
            for t in targets:
                if t is current:
                    # The assignment stays even when the route is currently
                    # unsafe: the enemy army may move away later, and
                    # re-assigning every turn would make the detector
                    # oscillate between squares.
                    return current
        if not targets:
            return None
        # Pick a square that no other detector is already responsible for.
        taken = {
            id(place)
            for other_key, place in assignments.items()
            if other_key != key
        }
        free = [c for c in targets if id(c) not in taken]
        # Prefer a square this detector can actually reach without walking
        # into enemy fire.
        for candidate in free:
            if self._detector_route_is_safe(detector, candidate):
                assignments[key] = candidate
                return candidate
        for candidate in free:
            assignments[key] = candidate
            return candidate
        # Every square is taken: fall back to the first one.
        target = targets[0]
        assignments[key] = target
        return target

    def _maintain_hidden_enemy_sweep(self):
        """Send detectors to hunt for a hidden enemy.

        Returns True when at least one detector was dispatched.
        """
        # ``_enemy_is_known`` records that the enemy has been seen at least
        # once; call it first so the flag is up to date even when the
        # explorer's recall path did not run this turn.
        self._enemy_is_known()
        # Note every invisible building a detector revealed this tick, so the
        # army can be sent to destroy it (the detection itself lasts 1 tick).
        self._remember_detected_hidden_buildings()
        if not self._hidden_enemy_needs_sweep():
            self._hidden_enemy_sweep_active = False
            return False
        # No detector yet?  Build one first: the mod's build script may not
        # ask for any (crazyMod's robot script only builds the static
        # ``tour_radar``, which cannot move to the enemy base).
        self._ensure_detector_squad()
        detectors = self._sweep_detector_units()
        if not detectors:
            self._hidden_enemy_sweep_active = False
            return False
        targets = self._hidden_enemy_sweep_targets()
        if not targets:
            self._hidden_enemy_sweep_active = False
            return False
        self._hidden_enemy_sweep_active = True
        dispatched = False
        # A detector must stay ON the revealed hidden building: the army can
        # only attack what it can see, and only a detector standing next to
        # the hatchery keeps it visible (the detection lasts a single tick
        # otherwise, so the army would arrive at an empty square).
        parked = self._park_detector_on_hidden_building(detectors)
        for u in detectors:
            if u is parked:
                dispatched = True
                continue
            target = self._sweep_assignment_for(u, targets)
            if target is None:
                continue
            if getattr(u, "place", None) is target:
                # Already there: the detector has swept this square.
                continue
            # The detector is fragile: a route that crosses a square under
            # enemy fire kills it (crazyMod z5: the 6 detectors died at
            # sq 1,1 under the neutral army's catapults while walking to
            # the enemy base).  Wait for the army to clear that square
            # instead of feeding detectors into the guns.
            if not self._detector_route_is_safe(u, target):
                continue
            if u.orders and u.orders[0].keyword == "go":
                last = u.orders[-1]
                if getattr(last, "target", None) is target:
                    # Already on its way there — do not cancel the order,
                    # that would make it turn around every turn.
                    dispatched = True
                    continue
            u.cancel_all_orders()
            try:
                u.take_order(["go", target.id])
            except Exception:
                continue
            dispatched = True
        return dispatched

    def _park_detector_on_hidden_building(self, detectors):
        """Keep one detector on the square of a known hidden building.

        Returns the parked detector, or None when there is nothing to park
        on / no detector is available.

        暴雪等价机制：当 AI 知道某个格子**曾经**有隐形建筑（但那栋楼
        已经被拆掉了），探测器也要留在那一格 —— 因为敌人随时会在原地
        重建一栋隐形的孵化场。没有探测器盯着，重建的隐形基地就永远
        找不回来了（crazyMod：couveuse 被拆后原地重建 pouponniere /
        laboratoire_larvaire，AI 完全没察觉）。
        """
        if not detectors:
            return None
        notes = self._hidden_building_notes_alive()
        place = None
        if notes:
            place = getattr(notes[0], "place", None)
        if place is None:
            suspects = self._hidden_base_suspect_places()
            if suspects:
                place = suspects[0]
        if place is None:
            return None
        place = self._world_place_for_pathfinding(place)
        if place is None:
            return None
        # Already parked on it?
        for u in detectors:
            if getattr(u, "place", None) is place:
                self._hidden_building_parked = u
                return u
        # Pick the closest detector and send it there.
        best = None
        best_dist = None
        for u in detectors:
            up = getattr(u, "place", None)
            if up is None:
                continue
            d = (up.x - place.x) ** 2 + (up.y - place.y) ** 2
            if best_dist is None or d < best_dist:
                best_dist = d
                best = u
        if best is None:
            return None
        if not (best.orders and best.orders[0].keyword == "go"):
            best.cancel_all_orders()
        try:
            best.take_order(["go", place.id])
        except Exception:
            return None
        self._hidden_building_parked = best
        return best

    def _send_explorer(self):
        candidates = self.best_explorers()
        if not candidates:
            return
        best_explorer = candidates[0]
        keep_wood_scouts = bool(
            self._wood_below_pending_building()
            and self._later_age_startable_production_wood()
        )
        workers = getattr(self, "_workers", ()) or ()
        # Detectors that are sweeping for a hidden enemy must not be recalled
        # home just because the AI spotted (and killed) the visible part of
        # the enemy base — the invisible hatchery is still standing.
        sweep_units = set(self._sweep_detector_units()) if self._sweeping_for_hidden_enemy() else set()
        explorers = [
            u
            for u in self.units
            if u.orders
            and u.orders[0].keyword == "auto_explore"
            and not (keep_wood_scouts and u in workers)
            and u not in sweep_units
        ]

        def _recall(u):
            # Explore is no longer imperative, but stop first anyway so recall
            # is not left behind a leftover explore tick (jl1 vs 1.3.8.1).
            if u.orders and u.orders[0].keyword == "auto_explore":
                u.take_order(["stop"])
            if self.units:
                u.take_order(["go", self.units[0].place.id])

        def _mark_scout(u):
            # Flag the unit that is actually exploring so the economy passes
            # leave it alone (see ``_is_dedicated_scout``).
            for other in self.units:
                if getattr(other, "_is_scout", False) and other is not u:
                    try:
                        other._is_scout = False
                    except Exception:
                        pass
            try:
                u._is_scout = True
            except Exception:
                pass

        # The scout has done its job as soon as the enemy is known.  Keeping
        # it on ``auto_explore`` then means it walks *into* the enemy base
        # and stands there until it is killed.
        #
        # On res jl1 the map has a single starting peasant, so the scout IS
        # the whole economy: it died at 38 s at the human base and the AI
        # had no villager at all until 138 s (the town hall finally trained
        # replacements).  Those 100 idle seconds are a large part of why the
        # attack slipped past 20 minutes.
        #
        # So: once the enemy is known, the scout walks home and rejoins the
        # economy.  It stays the "dedicated scout" only while the enemy is
        # still unknown.
        if self._enemy_is_known():
            for u in explorers:
                _recall(u)
                try:
                    u._is_scout = False
                except Exception:
                    pass
            return

        if (
            best_explorer.orders
            and best_explorer.orders[0].keyword == "auto_explore"
        ):
            for u in explorers:
                if u is not best_explorer:
                    _recall(u)
            _mark_scout(best_explorer)
            return

        current = explorers[0] if explorers else None
        if current is not None:
            if (
                value_as_an_explorer(current)[0]
                == value_as_an_explorer(best_explorer)[0]
            ):
                for u in explorers[1:]:
                    _recall(u)
                _mark_scout(current)
                return
            for u in explorers:
                _recall(u)
        best_explorer.take_order(["auto_explore"])
        _mark_scout(best_explorer)

    def _remove_far_candidates(self, candidates, start, limit):
        ids = {o.id: o for o in candidates}
        c = []
        queue = [start]
        done = []
        while queue and len(c) < limit:
            room = queue.pop(0)
            for o in room.objects:
                if o.id in ids:
                    c.append(ids[o.id])
                    if len(c) >= limit:
                        break
            if room in done:
                continue
            for e in room.exits:
                next_room = e.other_side.place
                if next_room not in done:
                    queue.append(next_room)
            done.append(room)
        return c

    def is_ok_for_warehouse(self, z, resource_type):
        # Eventually, to completely avoid cheating, is_ok() would
        # return True if "no owned warehouse and no remembered enemy".
        # a warehouse (allied or not) must not be already there
        for o2 in z.objects:
            if resource_type in getattr(o2, "storable_resource_types", ()):
                return False
        # a resource must be there
        for o in z.objects:
            if isinstance(o, Deposit) and o.resource_type == resource_type:
                return True

    def choose(self, c, resource_type=None, starting_place=None, random=False):
        if not self.units:
            return

        def is_ok(o):
            return (
                o.place is not None
                and (
                    resource_type is None
                    or self.is_ok_for_warehouse(o.place, resource_type)
                )
                and not self.square_is_dangerous(o.place)
                and (
                    not isinstance(o, Deposit)
                    or getattr(o, "qty", 0) > 0
                )
            )

        k = f"{c} {resource_type} {starting_place}"
        if k in self._previous_choose and not random:
            o = self._previous_choose[k]
            if (o in self.perception or o in self.memory) and is_ok(o):
                #                warning("useful cache %s %s", c, resource_type)
                return o
            else:
                del self._previous_choose[k]
        if starting_place is None:
            starting_place = self.units[0].place
        candidates = [
            o
            for o in self.perception.union(self.memory)
            if self.check_type(o, c) and is_ok(o)
        ]
        candidates = sorted(
            candidates, key=lambda x: x.id
        )  # avoid synchronization errors
        if len(candidates) > 10:
            candidates = self._remove_far_candidates(candidates, starting_place, 10)
        else:
            candidates.sort(
                key=lambda x: starting_place.shortest_path_distance_to(
                    x.place, self, avoid=True
                )
            )
            while candidates and starting_place.shortest_path_distance_to(
                candidates[-1].place, self, avoid=True
            ) is float("inf"):
                del candidates[-1]  # no path
        if random:
            if candidates:
                p = candidates[0].place
                candidates = sorted(
                    [o for o in candidates if o.place is p],
                    key=self._deposit_priority,
                    reverse=True,
                )
        for o in candidates:
            if not random:
                self._previous_choose[k] = o
            return o

    def _invalidate_play_derived_counts(self):
        """Drop production/plan memo after a train/build/research order this turn."""
        memo = getattr(self, "_play_memo", None)
        if not memo:
            return
        memo.pop("_nb_prod_name_counts", None)
        memo.pop("_nb_prod_class_counts", None)
        for key in list(memo):
            if isinstance(key, tuple) and key and key[0] in _PLAY_PROD_MEMO_PREFIXES:
                del memo[key]

    def _add_type_name_counts(self, counts, obj):
        names = set()
        tn = getattr(obj, "type_name", None)
        if tn:
            names.add(tn)
        expanded = getattr(obj, "expanded_is_a", None)
        if expanded:
            names.update(expanded)
        for name in names:
            counts[name] = counts.get(name, 0) + 1

    def _ensure_nb_name_counts(self):
        memo = getattr(self, "_play_memo", None)
        if memo is None:
            return None
        counts = memo.get("_nb_name_counts")
        if counts is not None:
            return counts
        counts = {}
        for u in self.units:
            self._add_type_name_counts(counts, u)
        memo["_nb_name_counts"] = counts
        return counts

    def _ensure_nb_prod_name_counts(self):
        memo = getattr(self, "_play_memo", None)
        if memo is None:
            return None
        counts = memo.get("_nb_prod_name_counts")
        if counts is not None:
            return counts
        counts = {}
        for u in self.units:
            if isinstance(u, BuildingSite):
                self._add_type_name_counts(counts, u.type)
                continue
            if not u.orders:
                continue
            o = u.orders[0]
            if getattr(o, "is_deferred", False):
                continue
            if o.keyword in _PROD_ORDER_KEYWORDS:
                self._add_type_name_counts(counts, o.type)
        memo["_nb_prod_name_counts"] = counts
        return counts

    def _nb_class_count(self, cls, production=False):
        memo = getattr(self, "_play_memo", None)
        cache_key = "_nb_prod_class_counts" if production else "_nb_class_counts"
        cache = None if memo is None else memo.get(cache_key)
        if cache is not None and cls in cache:
            return cache[cls]
        n = 0
        if production:
            for u in self.units:
                if isinstance(u, BuildingSite) and isinstance(u.type, cls):
                    n += 1
                    continue
                if not u.orders:
                    continue
                o = u.orders[0]
                if getattr(o, "is_deferred", False):
                    continue
                if o.keyword in _PROD_ORDER_KEYWORDS and isinstance(o.type, cls):
                    n += 1
        else:
            for u in self.units:
                if isinstance(u, cls):
                    n += 1
        if memo is not None:
            if cache is None:
                cache = {}
                memo[cache_key] = cache
            cache[cls] = n
        return n

    def _nb_scan(self, types, production=False):
        n = 0
        if production:
            for u in self.units:
                if isinstance(u, BuildingSite) and self.check_type(u.type, types):
                    n += 1
                    continue
                if not u.orders:
                    continue
                o = u.orders[0]
                if getattr(o, "is_deferred", False):
                    continue
                if o.keyword in _PROD_ORDER_KEYWORDS and self.check_type(
                    o.type, types
                ):
                    n += 1
        else:
            for u in self.units:
                if self.check_type(u, types):
                    n += 1
        return n

    def _nb_lookup(self, types, production=False):
        if (
            types
            and isinstance(types, list)
            and isinstance(types[0], str)
            and types[0] in (getattr(self, "upgrades", None) or ())
        ):
            return 0 if production else 1
        if isinstance(types, list) and len(types) == 1:
            return self._nb_lookup(types[0], production=production)
        if isinstance(types, str):
            counts = (
                self._ensure_nb_prod_name_counts()
                if production
                else self._ensure_nb_name_counts()
            )
            if counts is not None:
                return counts.get(types, 0)
        elif isinstance(types, type):
            return self._nb_class_count(cls=types, production=production)
        else:
            tn = getattr(types, "type_name", None)
            if isinstance(tn, str) and not isinstance(types, type):
                counts = (
                    self._ensure_nb_prod_name_counts()
                    if production
                    else self._ensure_nb_name_counts()
                )
                if counts is not None:
                    return counts.get(tn, 0)
        memo = getattr(self, "_play_memo", None)
        if memo is not None:
            try:
                key_types = tuple(types) if isinstance(types, list) else types
                key = ("nbprod" if production else "nbscan", key_types)
                if key in memo:
                    return memo[key]
            except TypeError:
                key = None
            n = self._nb_scan(types, production=production)
            if key is not None:
                memo[key] = n
            return n
        return self._nb_scan(types, production=production)

    def nb(self, types):
        return self._nb_lookup(types, production=False)

    def _nb_in_production(self, types):
        # 只统计正在执行（队首）的生产命令。auto_explore / auto_attack 是
        # imperative，普通 build 会被 take_order 排到后面且永远到不了队首；
        # 若把这些卡住的 build 算进 future_nb，AI 会以为兵营已在造而不再下单。
        return self._nb_lookup(types, production=True)

    def future_nb(self, types):
        return self.nb(types) + self._nb_in_production(types)

    def _worker_orders_priority(self, u):
        if not u.orders:
            return (0,)
        if u.orders[0].keyword == "gather":
            return (1, self._deposit_priority(u.orders[0].target))
        return (2,)

    def order(self, nb, types, order, near=None, requisition=False):
        order_id = repr((types, order))
        if order_id in self._orders:
            for unit_order in list(self._orders[order_id]):
                if unit_order.is_complete:
                    self._orders[order_id].remove(unit_order)
                elif (
                    unit_order.unit.place is None
                    or unit_order not in unit_order.unit.orders
                ):
                    self._orders[order_id].remove(unit_order)
        else:
            self._orders[order_id] = []
        if len(self._orders[order_id]) >= nb:
            return
        units = [u for u in self.units if self.check_type(u, types)]
        while units:
            if requisition:
                units.sort(key=self._worker_orders_priority)
            u = units.pop(0)
            # auto_attack is still imperative; explore is not, but stop both
            # before requisition/upgrade so the new order is queue head.
            if (
                u.orders
                and u.orders[0].keyword in ("auto_explore", "auto_attack")
                and (
                    requisition
                    or order[0] in ("upgrade_to", "build", "repair", "gather")
                )
            ):
                u.take_order(["stop"])
            if requisition or not u.orders:
                # Take cargo home before building: re-tasking a carrier
                # discards its load (WC3 b2: wood carrier became builder,
                # then stood in repair with 4 wood for 15s).
                if self._worker_is_carrying(u):
                    continue
                if u.orders and u.orders[0].keyword in ("build", "repair"):
                    continue
                if order[0] == "build" and len(order) >= 2:
                    if not worker_can_build(u, order[1]):
                        continue
                if order[0] == "repair":
                    if not worker_can_repair(u):
                        continue
                    if len(order) >= 2:
                        target = self.get_object_by_id(order[1])
                        if isinstance(target, BuildingSite) and (
                            getattr(target, "_self_construct", False)
                            or getattr(getattr(target, "type", None), "self_constructs", 0)
                        ):
                            continue
                        # fishing_ship is a Worker with can_repair, but land
                        # scaffolds must not pull boats off deep_fish / shore_fish.
                        if getattr(u, "airground_type", "ground") == "water":
                            tgt_place = getattr(target, "place", None)
                            if getattr(target, "airground_type", None) != "water" and not getattr(
                                tgt_place, "is_water", False
                            ):
                                continue
                order_cls = ORDERS_DICT.get(order[0])
                if order_cls is not None and not order_cls.is_allowed(u, *order[1:]):
                    continue
                # Water gatherers are not counted in _gathered_deposits (only
                # ground peasants are). Decrement only when the worker actually
                # takes the new order, and only if the deposit was tracked.
                if requisition and u.orders and u.orders[0].keyword == "gather":
                    try:
                        self._gathered_deposits[u.orders[0].target] -= 1
                    except Exception:
                        pass
                u.take_order(order)
                if order and order[0] in _PROD_ORDER_KEYWORDS:
                    self._invalidate_play_derived_counts()
                if u.orders and u.orders[0].keyword == order[0]:
                    self._orders[order_id].append(u.orders[0])
                    if len(self._orders[order_id]) >= nb:
                        return

    def potential(self, cost):
        result = 9999
        for i, res in enumerate(self.resources):
            if cost[i]:
                result = min(result, res // cost[i])
        return result

    def _map_has_water(self):
        cached = getattr(self, "_map_has_water_cached", None)
        if cached is not None:
            return cached
        world = getattr(self, "world", None)
        if world is None:
            self._map_has_water_cached = False
            return False
        # Prefer water_squares even when empty (land-only maps); avoid rescanning squares.
        water_squares = getattr(world, "water_squares", None)
        if water_squares is not None:
            result = len(water_squares) > 0
        else:
            result = any(
                getattr(sq, "is_water", False)
                for sq in getattr(world, "squares", ())
            )
        self._map_has_water_cached = result
        return result

    def _type_needs_water(self, type_name_or_class):
        if isinstance(type_name_or_class, str):
            cls = rules.unit_class(self.equivalent(type_name_or_class))
        else:
            cls = type_name_or_class
        if cls is None:
            return False
        if getattr(cls, "airground_type", None) == "water":
            return True
        if getattr(cls, "is_buildable_near_water_only", False):
            return True
        if getattr(cls, "is_buildable_on_water_only", False):
            return True
        return False

    def get(self, nb, type):
        if not self._map_has_water() and self._type_needs_water(type):
            return True
        type_name = type if isinstance(type, str) else getattr(type, "__name__", None)
        if type_name is None:
            return False
        getting = getattr(self, "_getting", None)
        if getting is None:
            getting = set()
            self._getting = getting
        # Re-entrancy guard: gather→ensure storage→get(same) must not recurse.
        if type_name in getting:
            return False
        getting.add(type_name)
        try:
            self._safe_cnt = 0
            return self._get(nb, [type])
        finally:
            getting.discard(type_name)

    def _collapse_ai_get_types_for_log(self, types):
        """Civ skins of one semantic type log as this player's equivalent.

        ``get_makers(house)`` lists peasant plus every race villager. Dumping
        that list looks like the AI wants Chinese/Mongol/Frank workers.
        """
        names = []
        for t in types:
            if t is None:
                continue
            if isinstance(t, str):
                names.append(t)
            else:
                names.append(getattr(t, "__name__", None) or repr(t))
        if len(names) <= 1:
            return names
        race_sources = getattr(rules, "_race_equivalent_sources", None)
        votes = {}
        for name in names:
            sources = ()
            if callable(race_sources):
                sources = race_sources(name) or ()
            for key in sources or (name,):
                votes[key] = votes.get(key, 0) + 1
        if len(votes) != 1:
            return names
        semantic = next(iter(votes))
        eq = getattr(self, "equivalent", None)
        if callable(eq):
            mapped = eq(semantic)
            if mapped:
                return [mapped]
        return [semantic]

    def _get(self, nb, types):
        # Cycle guard: maker resolution can bounce between types (e.g. a
        # worker whose makers collapse back to itself via is_a/equivalents);
        # nested get() calls reset _safe_cnt, so the counter alone cannot
        # stop the recursion. Track in-flight requests and bail out on a cycle.
        stack = getattr(self, "_get_stack", None)
        if stack is None:
            stack = set()
            self._get_stack = stack
        _items = types if isinstance(types, (list, tuple)) else [types]
        key = tuple(
            t if isinstance(t, str) else getattr(t, "__name__", repr(t))
            for t in _items
        )
        if key in stack:
            return False
        stack.add(key)
        try:
            return self._get_body(nb, types)
        finally:
            stack.discard(key)

    def _get_body(self, nb, types):
        if not hasattr(self, "_safe_cnt"):
            self._safe_cnt = 0
        if isinstance(types, str):
            types = [types]
        elif not isinstance(types, (list, tuple)):
            types = [types]
        if self.nb(types) >= nb:
            return True
        if self.future_nb(types) >= nb:
            return False
        self._safe_cnt += 1
        if self._safe_cnt > 10:
            info(
                "AI has trouble getting: %s %s",
                nb,
                self._collapse_ai_get_types_for_log(types),
            )
            return False
        for wanted in types:
            if isinstance(wanted, str):
                unit_class = rules.unit_class(wanted)
                if unit_class is None:
                    warning("无效的单位类型: %s", wanted)
                    continue
                wanted = unit_class
            elif wanted is None:
                continue
            elif not hasattr(wanted, "__name__"):
                warning("无效的单位类型: %s", wanted)
                continue

            # 获取制造者类型列表
            makers = rules.get_makers(wanted)
            if not makers:
                # Civ equivalents (e.g. frank_barracks, chinese_villager) may have
                # no direct makers; fall back to an is_a ancestor that does.
                for parent in getattr(wanted, "expanded_is_a", ()) or ():
                    if parent == getattr(wanted, "__name__", None):
                        continue
                    if rules.get_makers(parent):
                        return self._get(nb, parent)
                continue

            # Prefer makers we already own, then makers that are themselves
            # obtainable. Collapse civ building shells (portuguese_barracks,
            # vietnamese_archery, …) to a semantic name workers can produce so
            # get(militia) does not recurse through every civ shell and burn
            # safe_cnt with "trouble getting".
            ordered = []
            seen = set()

            def _push(name):
                if name and name not in seen:
                    seen.add(name)
                    ordered.append(name)

            def _obtainable_maker(name):
                if not name:
                    return name
                if self.nb(name) > 0:
                    return name
                get_direct = getattr(rules, "get_direct_makers", None)
                if callable(get_direct) and get_direct(name):
                    return name
                race_sources = getattr(rules, "_race_equivalent_sources", None)
                if callable(race_sources):
                    for semantic in race_sources(name):
                        if self.nb(semantic) > 0:
                            return semantic
                        if callable(get_direct) and get_direct(semantic):
                            return semantic
                        if rules.get_makers(semantic):
                            return semantic
                mc = rules.unit_class(name)
                for parent in getattr(mc, "expanded_is_a", ()) or ():
                    if parent == name:
                        continue
                    if self.nb(parent) > 0 or rules.get_makers(parent):
                        return parent
                return name

            for m in makers:
                if self.nb(m) > 0:
                    _push(_obtainable_maker(m))
            for m in makers:
                if self.nb(m) > 0:
                    continue
                m2 = _obtainable_maker(m)
                if self.nb(m2) > 0:
                    _push(m2)
                    continue
                if rules.get_makers(m2):
                    _push(m2)
                    continue
                mc = rules.unit_class(m2)
                for parent in getattr(mc, "expanded_is_a", ()) or ():
                    if parent == m2:
                        continue
                    if rules.get_makers(parent):
                        _push(parent)
                        break
            owned = [m for m in ordered if self.nb(m) > 0]
            rest = [m for m in ordered if self.nb(m) == 0]
            buildable = self._worker_buildable_type_names()
            rest = [m for m in rest if m in buildable] + [
                m for m in rest if m not in buildable
            ]
            makers = owned + rest
            if not makers:
                for parent in getattr(wanted, "expanded_is_a", ()) or ():
                    if parent == getattr(wanted, "__name__", None):
                        continue
                    if rules.get_makers(parent):
                        return self._get(nb, parent)
                continue

            # 检查是否已有该类型的制造者
            if self.nb(makers) > 0:
                try:
                    # 尝试建造或培训单位
                    future_count = self.future_nb(types)
                    target_count = nb - future_count
                    if target_count > 0:
                        self.build_or_train_or_upgradeto_or_summon(
                            wanted, target_count
                        )
                    break
                except Exception as e:
                    # Avoid formatting e when RecursionError: str(e) can recurse again.
                    wanted_name = (
                        wanted.__name__ if hasattr(wanted, "__name__") else wanted
                    )
                    try:
                        detail = str(e)
                    except Exception:
                        detail = "<unprintable>"
                    warning(
                        "创建单位时出错: %s - %s: %s",
                        wanted_name,
                        e.__class__.__name__,
                        detail,
                    )
            elif makers:
                # 递归获取制造者
                if self._trainer_blocked_by_later_age_wood(makers[0]):
                    return False
                if not self._get(1, makers[0]):
                    # 如果无法获取制造者，尝试其他可能的制造者
                    for maker in makers[1:]:
                        if self._get(1, maker):
                            return True
                    return False
                return False
        return False

    def _population_headroom(self):
        return self.available_population - self.used_population

    def _is_house_type(self, building_type):
        houses = self._housing_type_names()
        if isinstance(building_type, str):
            return building_type in houses
        return getattr(building_type, "type_name", None) in houses

    def _ensure_housing(self, min_headroom=2):
        """Build faction supply when population is tight (any pop-providing non-base)."""
        from .worldrequirements import requirements_satisfied

        if self._population_headroom() > min_headroom:
            return False
        if self.available_population >= self.world.population_limit:
            return False
        houses = self._housing_type_names()
        if not houses:
            return False
        buildable = self._worker_buildable_type_names()
        wanted_resources = []
        for house in houses:
            house_cls = rules.unit_class(house)
            if house_cls is None:
                continue
            if house not in buildable:
                continue
            # Do not chase castle_age (via walls) just to unlock castle housing.
            if not requirements_satisfied(self, getattr(house_cls, "requirements", ())):
                continue
            if self.future_nb(house) > self.nb(house):
                continue
            missing = self.missing_resources(house_cls.cost)
            if missing:
                # The house is unaffordable.  Nothing else in the engine asks
                # the workers for the missing resources, so the AI silently
                # sits at the population cap forever.
                #
                # This was a hard deadlock on jl1 (AI start square 2,1): the
                # AI paid 7 gold + 9 wood for a barracks, was left with
                # 1 gold / 0 wood, and could not afford either the 4-gold
                # peasant or the 5-wood house.  The population stayed capped
                # at 9/9 for eight minutes and the first soldier only came
                # out at ~15 min instead of ~8 min.
                for idx in missing:
                    if idx not in wanted_resources:
                        wanted_resources.append(idx)
                continue
            cost = getattr(house_cls, "cost", None) or ()
            reserve = self._plan_expensive_wood_reserve(ignore_age_defer=True)
            farm_w = self._age_up_farm_wood_reserve()
            if (
                len(cost) > 1
                and cost[1] > 0
                and (
                    (reserve and self.resources[1] - cost[1] < reserve)
                    or (farm_w and self.resources[1] - cost[1] < farm_w)
                )
            ):
                # A house that unblocks *population* must never be blocked by
                # the wood reserve for a future production building.
                #
                # This was a hard deadlock on jl3: the dark-age reserve was
                # 175 (barracks) + 60 (farm) + 100 (mill chain) = 335 wood
                # while the AI only had 300, so ``_ensure_housing`` refused
                # to build the 25-wood house.  With the population cap reached
                # (``head=0 avail=5 used=5``) ``Computer.gather`` returned
                # None, no 5th villager could ever be trained, the get line
                # stayed on ``get 8 peasant`` forever, and the AI never
                # attacked.
                #
                # The reserve exists to protect the *barracks / workshop* money
                # from being spent on something else; the workers that will
                # earn that wood back are exactly what the house unlocks.
                # So the reserve is skipped whenever the population is
                # actually blocked.
                pop_blocked = self._population_headroom() <= 0
                if not pop_blocked:
                    continue
            self.build_or_train_or_upgradeto_or_summon(house)
            return True
        if wanted_resources:
            # Ask the workers for what the house needs.  Without this the
            # population cap is a silent deadlock (see above).
            self._send_workers_toward_resources(wanted_resources)
        return False

    def gather(self, cost, population):
        missing = self.missing_resources(cost)
        if missing:
            self._ensure_resource_buildings(missing)
            self._idle_resource_buildings_produce()
            # e.g. knight needs food: send peasants to harvest farms, not only gold/wood
            self._send_workers_toward_resources(missing)
            if 2 in missing:
                need_w = self._cultivate_missing_wood()
                if need_w and self.resources[1] < need_w:
                    self._send_workers_toward_resources([1])
            # Wood for the *next production building* (AoE2 barracks 175) and
            # for replanting the farms is never part of ``missing`` -- the get
            # line only asks for food (500 for the feudal click).  Without this
            # branch no villager ever picked up an axe on jl3, the farms died
            # for good, food stalled around 300 and the AI never attacked.
            if 1 not in missing:
                need_wood = self._plan_wood_building_cost(ignore_age_defer=True)
                need_wood += self._farm_recultivate_wood()
                need_wood += self._food_building_wood_need()
                if need_wood and self.resources[1] < need_wood:
                    self._send_workers_toward_resources([1])
            return
        if population != 0 and population > self._population_headroom():
            if self._ensure_housing(min_headroom=population - 1):
                return
            if self.available_population >= self.world.population_limit:
                return
            return
        return True

    def _get_requirements(self, t):
        from .worldrequirements import (
            ANY_BUILDINGS,
            count_owned_buildings_of_group,
            iter_unmet_building_candidates,
            parse_requirement_clauses,
        )

        for clause in parse_requirement_clauses(t.requirements):
            if clause[0] == "has":
                r = clause[1]
                if not self.has(r):  # requirement (eventually is_a)
                    if rules.get(r, "class") == ["deposit"]:
                        return False
                    if not rules.get_makers(r):
                        return False
                    return self._get(1, r)  # exact type
            elif clause[0] == ANY_BUILDINGS:
                _, count, group = clause
                if count_owned_buildings_of_group(self, group) >= count:
                    continue
                pending = set()
                for mc in self._pending_production_makers(ignore_age_defer=True):
                    tn = getattr(mc, "type_name", None) or getattr(mc, "__name__", None)
                    if tn:
                        pending.add(tn)
                cands = list(iter_unmet_building_candidates(self, group))
                if pending:
                    cands.sort(key=lambda n: 0 if n in pending else 1)
                buildable = self._worker_buildable_type_names()
                land_only = not self._map_has_water()
                for r in cands:
                    if rules.get(r, "class") == ["deposit"]:
                        continue
                    # Cheapest feudal member is often fish_trap (fishing_ship only).
                    # On land maps get(water) returns True without building, so the
                    # old "return first _get" never reached blacksmith/stables.
                    if land_only and self._type_needs_water(r):
                        continue
                    eq = self.equivalent(r) if isinstance(r, str) else r
                    if r not in buildable and eq not in buildable:
                        continue
                    if not rules.get_makers(r) and not rules.get_makers(eq):
                        continue
                    return self._get(1, r)
                return False
        return True

    def _builders_place(self):
        starts = {}
        for u in self._workers:
            place = u.place
            if place is None:
                continue
            if getattr(place, "is_inside_place", False):
                place = place.outside
            if place is None or place.id is None:
                continue
            starts[place] = starts.get(place, 0) + 1
        if starts:
            return sorted(starts.items(), key=lambda x: (x[1], x[0].id))[-1][0]

    def _build_anchor_place(self, building_type):
        """Where to anchor a new building so its workers do not walk forever.

        ``_builders_place()`` returns the square where the *most* villagers
        currently stand.  In the dark age that is usually the forest the
        lumberjacks are working, so a farm placed relative to it ended up
        24 squares away from the town center: every 10-food trip cost 48
        squares of walking, which cut the harvest efficiency to ~30% and
        starved the AI (jl3: the AIs never reached ``get 8 peasant``).

        The food chain (mill -> farm) must be anchored on the drop-off
        building instead: the mill if it exists, otherwise the town center.
        Then farm <-> mill/TC is a couple of squares and the gather cycle is
        dominated by actual harvesting.
        """
        name = getattr(building_type, "type_name", None) or getattr(
            building_type, "__name__", None
        )
        if name in ("farm", "mill", "frank_mill", "briton_mill"):
            # Prefer an existing mill: the farm drops its food there.
            for u in getattr(self, "units", ()) or ():
                uname = getattr(u, "type_name", None)
                if uname in ("mill", "frank_mill", "briton_mill"):
                    place = getattr(u, "place", None)
                    if place is not None:
                        return place
            from .worldplayercomputer_sc_build import townhall_place

            tc = townhall_place(self)
            if tc is not None:
                return tc
        return self._builders_place()

    def _try_morph_from_larva(self, type_name):
        from .worldorders.production import ChangeToOrder, UpgradeToOrder

        unit_type = rules.unit_class(type_name)
        if unit_type is None:
            return False
        if not self.gather(unit_type.cost, unit_type.population_cost):
            return False
        for u in self.units:
            if type_name in (getattr(u, "can_upgrade_to", ()) or ()) and UpgradeToOrder.is_allowed(
                u, type_name
            ):
                u.take_order(["upgrade_to", type_name])
                self._invalidate_play_derived_counts()
                return True
            if not getattr(u, "morph_as_train", 0):
                continue
            if type_name in u.can_change_to and ChangeToOrder.is_allowed(u, type_name):
                u.take_order(["change_to", type_name])
                return True
        return False

    def _class_produces_type(self, maker_cls, type_name, attr):
        """True if maker class lists type_name, or a semantic race source of it."""
        if attr == "can_train":
            raw = rules.class_can_train(maker_cls)
            names = raw.keys() if isinstance(raw, dict) else (raw or ())
        else:
            names = rules.class_rules_attr(maker_cls, attr, ()) or ()
        if type_name in names:
            return True
        race_sources = getattr(rules, "_race_equivalent_sources", None)
        if not callable(race_sources):
            return False
        for semantic in race_sources(type_name):
            if semantic in names:
                return True
        return False

    def build_or_train_or_upgradeto_or_summon(self, t, nb=1):
        if t.__class__ == str:
            t = rules.unit_class(t)
        type = t.__name__
        makers = rules.get_makers(type)
        if self._get(1, makers) and self._get_requirements(t):
            for maker in makers:
                # TODO: choose one without orders if possible
                if self.nb(maker):
                    break
            maker_cls = rules.unit_class(maker)
            if type in rules.class_rules_attr(maker_cls, "can_upgrade_to"):
                if self.nb(maker) >= nb:
                    m = rules.unit_class(maker)
                    if self.gather(
                        [t.cost[i] - m.cost[i] for i in range(len(t.cost))],
                        t.population_cost - m.population_cost,
                    ):
                        self.order(nb, maker, ["upgrade_to", type])
                else:
                    self._get(nb, maker)
            elif self._class_produces_type(maker_cls, type, "can_build"):
                if not self.gather(t.cost, t.population_cost):
                    return
                stores = tuple(getattr(t, "storable_resource_types", ()) or ())
                if stores and self._warehouse_spend_blocked_by_wood_reserve(
                    getattr(t, "cost", None) or (),
                    stores=stores,
                    building_type=t,
                ):
                    return
                if ensure_field_provider_before_build(self, t):
                    return
                resource_type = (
                    t.storable_resource_types[0] if t.storable_resource_types else None
                )
                starting = self._build_anchor_place(t)
                if getattr(t, "is_buildable_near_water_only", False):
                    target = choose_near_water_build_target(
                        self, t, starting_place=starting
                    )
                elif self._is_house_type(t):
                    target = choose_house_build_target(
                        self, t, starting_place=starting
                    )
                else:
                    target = choose_build_target(
                        self, t, starting_place=starting, resource_type=resource_type
                    )
                if target is None and resource_type is not None:
                    # Town center already stores food/wood/gold, so mill/lumber/
                    # mining fail the "warehouse next to a deposit" check on the
                    # home square. Still place the building on any meadow — mill
                    # is required for farms even when the TC is the drop-off.
                    if self.nb(t):
                        return
                    target = choose_build_target(
                        self, t, starting_place=starting, resource_type=None
                    )
                if target is None and resource_type is None:
                    if getattr(t, "is_buildable_near_water_only", False):
                        target = choose_near_water_build_target(
                            self, t, starting_place=starting
                        )
                    else:
                        target = choose_build_target(self, t, starting_place=starting)
                if (
                    target is None
                    and not is_addon_type(t)
                    and not requires_build_field_type(t)
                    and not getattr(t, "is_buildable_anywhere", 0)
                ):
                    target = self.choose(
                        getattr(self.world, "building_land", "meadow"),
                        resource_type=resource_type,
                        starting_place=starting,
                    )
                    if target is None and resource_type is not None:
                        target = self.choose(
                            getattr(self.world, "building_land", "meadow"),
                            resource_type=None,
                            starting_place=starting,
                        )
                target = resolve_build_target(self, t, target)
                # Workers list semantic names; race shells resolve in BuildOrder.
                build_name = type
                builds = rules.class_rules_attr(maker_cls, "can_build", ()) or ()
                if build_name not in builds:
                    race_sources = getattr(rules, "_race_equivalent_sources", None)
                    if callable(race_sources):
                        for semantic in race_sources(type):
                            if semantic in builds:
                                build_name = semantic
                                break
                if target:
                    self.order(
                        build_worker_count(maker_cls, t),
                        maker,
                        ["build", build_name, target.id],
                        requisition=True,
                        near=target,
                    )
            elif self._class_produces_type(maker_cls, type, "can_train"):
                if (
                    self.nb(Worker)
                    and nb > self.nb(maker) * 3
                    and self.potential(t.cost) > self.nb(maker) * 100
                ):
                    # additional production sites
                    self.build_or_train_or_upgradeto_or_summon(maker)
                if not self.gather(t.cost, t.population_cost):
                    return
                trained = False
                host = find_train_host(self, maker, type)
                if host is not None:
                    host.take_order(["train", type])
                    self._invalidate_play_derived_counts()
                    trained = True
                elif self.nb(maker):
                    for u in self.units:
                        if (
                            self.check_type(u, maker)
                            and not u.orders
                            and building_can_operate(u)
                            and type in effective_can_train(u)
                        ):
                            u.take_order(["train", type])
                            self._invalidate_play_derived_counts()
                            trained = True
                            break
                if not trained:
                    self._try_morph_from_larva(type)
            elif type in rules.class_rules_attr(maker_cls, "can_research"):
                if self.gather(t.cost, t.population_cost):
                    self.order(1, maker, ["research", type])
            elif type in rules.class_rules_attr(maker_cls, "can_advance"):
                if self.gather(t.cost, t.population_cost):
                    issued = False
                    for u in self.units:
                        if not self.check_type(u, maker):
                            continue
                        if not building_can_operate(u):
                            continue
                        if u.orders:
                            kw = getattr(u.orders[0], "keyword", None)
                            if kw in ("advance", "research"):
                                issued = True
                                break
                            u.take_order(["stop"])
                        u.take_order(["advance", type])
                        self._invalidate_play_derived_counts()
                        issued = True
                        break
                    if not issued:
                        self.order(1, maker, ["advance", type], requisition=True)
            elif self._try_morph_from_larva(type):
                pass
            else:
                for skill in rules.unit_class(maker).can_use:
                    effect = rules.get(skill, "effect")
                    if effect and "summon" in effect[:1] and type in effect:
                        if rules.get(skill, "effect_target") == ["ask"]:
                            self.order(1, maker, ["use", skill, self.units[0].id])
                            # TODO select best place
                        else:
                            self.order(1, maker, ["use", skill])
                        break

                # 检查 can_use_tech
                if hasattr(rules.unit_class(maker), 'can_use_tech'):
                    for skill in rules.unit_class(maker).can_use_tech:
                        effect = rules.get(skill, "effect")
                        if effect and "summon" in effect[:1] and type in effect:
                            if rules.get(skill, "effect_target") == ["ask"]:
                                self.order(1, maker, ["use", skill, self.units[0].id])
                                # TODO select best place
                            else:
                                self.order(1, maker, ["use", skill])
                            break

                # 检查 can_use_skill
                if hasattr(rules.unit_class(maker), 'can_use_skill'):
                    for skill in rules.unit_class(maker).can_use_skill:
                        effect = rules.get(skill, "effect")
                        if effect and "summon" in effect[:1] and type in effect:
                            if rules.get(skill, "effect_target") == ["ask"]:
                                self.order(1, maker, ["use", skill, self.units[0].id])
                                # TODO select best place
                            else:
                                self.order(1, maker, ["use", skill])
                            break

    def _cataclysm_is_efficient(self, a, units):
        type_names = {u.type_name for u in units}
        e = rules.get(a, "effect")
        if e[0] == "summon":
            for item in e[1:]:
                if rules.get(item, "harm_level"):
                    for t in type_names:
                        if self.world.can_harm(item, t):
                            return True

    def _enemies_at(self, place):
        return [
            u
            for l in (self.perception, self.memory)
            for u in l
            if u.place is place and self.is_an_enemy(u)
        ]

    def _counter_skill_level(self):
        if not self.smart_units:
            return 0
        return max(0, min(100, getattr(self, "counter_skill", 100)))

    def _place_counter_score(self, place, units):
        """Sum of best vs bonuses each unit has against enemies at place."""
        skill = self._counter_skill_level()
        if skill <= 0:
            return 0
        enemies = self._enemies_at(place)
        if not enemies:
            return 0
        score = 0
        for u in units:
            score += max(u._get_vs_damage_bonus(e) for e in enemies)
        return score * skill

    def _attack_place_sort_key(self, place, units):
        menace = self.enemy_menace(place)
        counter = self._place_counter_score(place, units)
        if counter:
            return (menace, -counter)
        return (menace,)

    def _counter_priority_units(self, units, place):
        """Prefer units with mdg_vs/rdg_vs bonus vs enemies at place; keep enough menace."""
        enemies = self._enemies_at(place)
        skill = self._counter_skill_level()
        if not enemies or skill <= 0:
            return units
        ratio = self._attack_ratio
        if self.used_population >= self.world.population_limit - 5:
            ratio = min(100, ratio)
        min_menace = self.enemy_menace(place) * ratio // 100 + 1
        scored = sorted(
            units,
            key=lambda u: -(
                max(u._get_vs_damage_bonus(e) for e in enemies) * skill
                + u.menace * (100 - skill)
            ),
        )
        chosen = []
        menace = 0
        for u in scored:
            chosen.append(u)
            if u.speed > 0 and isinstance(u, Soldier):
                menace += u.menace
            if menace >= min_menace:
                break
        chosen_set = set(chosen)
        for u in units:
            if u in chosen_set:
                continue
            if not isinstance(u, Soldier):
                continue
            if getattr(u, "airground_type", None) != "ground" or u.speed <= 0:
                continue
            start = self._world_place_for_unit(u)
            if start is None:
                continue
            if self._unit_can_reach(u, place):
                chosen.append(u)
                continue
            if self._choose_transport_mode([u], place):
                chosen.append(u)
        return chosen

    def _blind_attack_targets(self):
        """Where to look for the enemy when the AI has never seen it.

        ``constant_attacks 1`` makes the AI attack ``_enemy_presence`` every
        tick.  When that list is empty (the AI never scouted, or its scout
        died before reaching the enemy base) ``_eventually_attack([])``
        produces only the home-guard group, so the whole army sits at home
        and never attacks at all.

        The fallback is the enemy *starting squares*: the map tells the
        engine where every player begins, so an army that cannot see the
        enemy can still walk to the most likely place to find it.  This is
        the difference between "never attacks" and "attacks at ~15 min".

        The squares are resolved **per player**, not per start slot:
        ``world.players_starts`` and ``world.players`` do not line up
        (``random_starts`` shuffles the slots, and a map with fewer slots
        than players reuses them).  Each player remembers the square it
        spawned on (``Player._map_start_square``), and only *hostile* players
        are considered — marching on an ally's town would be just as wrong
        as marching on one's own.

        Neutral wildlife (boars, deer) is skipped as well: those start
        squares are not anybody's town.
        """
        squares = []
        seen = set()
        own_base = {id(p) for p in self._home_base_places()}

        def _add(square):
            if square is None:
                return
            if id(square) in seen:
                return
            seen.add(id(square))
            squares.append(square)

        hostile = []
        for player in list(getattr(self.world, "players", ()) or ()):
            if player is self:
                continue
            try:
                if not self.player_is_a_hostile_enemy(player):
                    continue
            except Exception:
                continue
            try:
                from .worldplayerbase.base import player_is_wildlife_only

                if player_is_wildlife_only(player):
                    # Boars, deer, sheep: not anybody's town.
                    continue
            except Exception:
                pass
            hostile.append(player)

        if not hostile:
            # No enemy at all: there is nothing to march on.
            return []

        for player in hostile:
            square = getattr(player, "_map_start_square", None)
            if square is None:
                continue
            if id(square) in own_base:
                # Our own base (or a base we already guard).
                continue
            _add(square)

        if squares:
            return squares

        # The hostile players never recorded a spawn square (a map with no
        # starting units, or players created outside ``populate_map``).
        # Fall back to the raw start squares, minus everything that belongs
        # to us or to our allies.
        friendly = set(own_base)
        for player in list(getattr(self.world, "players", ()) or ()):
            if player is self:
                continue
            try:
                if self.player_is_a_hostile_enemy(player):
                    continue
            except Exception:
                continue
            square = getattr(player, "_map_start_square", None)
            if square is not None:
                friendly.add(id(square))
        grid = getattr(self.world, "grid", {}) or {}
        for name in list(getattr(self.world, "starting_squares", ()) or ()):
            square = grid.get(name)
            if square is None:
                continue
            if id(square) in friendly:
                continue
            _add(square)
        return squares

    def _eventually_attack(self, places, units=None):
        if units is None:
            units = list(self._idle_fighters)
        else:
            units = list(units)
        if not units:
            return
        places = list(places or ())
        if not places:
            # No known enemy position.  With ``constant_attacks 1`` this used
            # to mean "the whole army garrisons home and never attacks" —
            # on jl1 the intermediate AI simply never attacked when its
            # villagers did not explore.  Fall back to the enemy starting
            # squares so the army goes looking for the enemy instead of
            # sitting at home.
            fallback = self._blind_attack_targets()
            if fallback:
                places = fallback
        if not places:
            return
        places = sorted(
            places, key=lambda p: self._attack_place_sort_key(p, units)
        )
        units.sort(key=lambda u: getattr(u, "id", 0))
        if self.used_population < self.world.population_limit - 5:
            ratio = self._attack_ratio
        else:
            ratio = min(100, self._attack_ratio)

        def _menace_of(u):
            if getattr(u, "speed", 0) > 0:
                return int(getattr(u, "menace", 0) or 0)
            return 0

        homes = self._home_base_places()
        home_ids = {id(p) for p in homes}
        groups = assign_attack_groups_with_home(
            places,
            units,
            _menace_of,
            self.enemy_menace,
            ratio,
            homes,
            prefer_ids=getattr(self, "_home_guard_ids", ()),
        )
        guard_ids = []
        for place, group in groups:
            if id(place) in home_ids:
                guard_ids.extend(getattr(u, "id", id(u)) for u in group)
        self._home_guard_ids = tuple(guard_ids)
        sent = False
        for place, group in groups:
            if self._units_should_attack(group, place):
                self._send_units(group, place)
                sent = True
        if sent:
            return
        if places:
            place = places[0]
            temp_units = [u for u in units if u.time_limit and u.speed]
            if temp_units:
                self._send_units(temp_units, place)
            place = places[-1]
            if not self._friendly_presence(place):
                enemies = (
                    u
                    for l in (self.perception, self.memory)
                    for u in l
                    if u.place is place and self.is_an_enemy(u)
                )
                for u, a in self._cataclysm_users:
                    if u.orders or not self._cataclysm_is_efficient(a, enemies):
                        continue
                    move_target = movement_target_for_unit(u, place, self)
                    path = self._unit_path(u, move_target, places=True)
                    if path and len(path) > 2:
                        u.take_order(["go", path[-2].id], forget_previous=False)
                    u.take_order(["use", a, place.id], forget_previous=False)
                    if u.orders and not u.orders[0].is_impossible:
                        u.take_order(["go", u.place.id], forget_previous=False)

    @property
    def _idle_fighters(self):
        return [
            u
            for u in self.units
            if isinstance(u, Soldier)
            and not getattr(u, "is_inside", False)
            and not self._is_livestock_unit(u)
            and not (
                getattr(u, "airground_type", None) == "air"
                and getattr(u, "transport_capacity", 0) > 0
            )
            and (
                not u.orders
                or len(u.orders) == 1
                and u.orders[0].keyword == "go"
                and u.orders[0].target not in self._enemy_presence
            )
        ]

    def _update_time_has_come(self):
        self._waiting_menace = {}
        self._waiting_units = {}
        for u in self.units:
            for o in u.orders[:1]:
                if o.keyword == "wait":
                    try:
                        self._waiting_menace[o.target] += u.menace
                        self._waiting_units[o.target].append(u)
                    except:
                        self._waiting_menace[o.target] = u.menace
                        self._waiting_units[o.target] = [u]
        self._time_has_come = {}
        for place in self._waiting_units:
            self._time_has_come[place] = self._is_powerful_enough(
                self._waiting_units.get(place, ()), place
            )
        cancel = set()
        for place in self._waiting_menace:
            if not self._is_powerful_enough(self.units, place):
                for u in self.units:
                    for o in u.orders:
                        if o.keyword == "wait" and o.target is place:
                            cancel.add(u)
        for u in cancel:
            u.cancel_all_orders()

    def time_has_come(self, place):
        if place in self._cataclysmic_places:
            return False
        try:
            return self._time_has_come[place]
        except:
            return False

    def _friendly_presence(self, place):
        return place in self._places_with_friends

    def _unit_path(self, unit, dest, places=False, avoid=False):
        origin = self._world_place_for_unit(unit)
        dest = self._world_place_for_pathfinding(dest)
        if origin is None or dest is None:
            return [] if places else None
        return origin.shortest_path_to(
            dest, self, plane=path_plane(unit), places=places, avoid=avoid
        )

    def _unit_can_reach(self, unit, dest, avoid=False):
        dest = self._world_place_for_pathfinding(dest)
        if dest is None:
            return False
        origin = self._world_place_for_unit(unit)
        if origin is None:
            return False
        plane = path_plane(unit)
        key = ("can_reach", id(origin), id(dest), plane, avoid)

        def _compute():
            move_target = movement_target_for_unit(unit, dest, self)
            # Reachability only: ``can_reach`` runs the exit-graph A* and
            # stops at the destination, without mutating the shared
            # ``world.g`` graph and without reconstructing the path.
            # The old ``shortest_path_to(places=True)`` call answered the
            # same yes/no question but paid for both.
            if _USE_CAN_REACH:
                try:
                    return bool(
                        origin.can_reach(
                            move_target, self, plane=plane, avoid=avoid
                        )
                    )
                except AttributeError:
                    # Duck-typed origin (tests / stubs) without the
                    # reachability helper: fall back to the path search.
                    pass
            path = origin.shortest_path_to(
                move_target, self, plane=plane, places=True, avoid=avoid
            )
            return bool(path)

        return self._play_memo_get(key, _compute)

    def _amphibious_transport_cost(self, unit, dest_place):
        start = self._world_place_for_unit(unit)
        dest_place = self._world_place_for_pathfinding(dest_place)
        if start is None or dest_place is None:
            return float("inf")
        route = find_amphibious_crossing(start, dest_place, self)
        if route is None or not self._available_water_transports():
            return float("inf")
        load_land, load_water, unload_water, unload_land = route
        leg1 = start.shortest_path_distance_to(load_land, self, "ground")
        if leg1 is None or leg1 == float("inf"):
            return float("inf")
        leg2 = load_water.shortest_path_distance_to(unload_water, self, "water")
        if leg2 is None or leg2 == float("inf"):
            return float("inf")
        leg3 = unload_land.shortest_path_distance_to(dest_place, self, "ground")
        if leg3 is None or leg3 == float("inf"):
            leg3 = 0
        return leg1 + leg2 + leg3

    def _airborne_transport_cost(self, unit, dest_place):
        start = self._world_place_for_unit(unit)
        dest_place = self._world_place_for_pathfinding(dest_place)
        if start is None or dest_place is None or getattr(dest_place, "is_water", False):
            return float("inf")
        if not self._available_air_transports():
            return float("inf")
        unload_land = movement_target_for_unit(unit, dest_place, self)
        if getattr(unload_land, "is_water", False):
            return float("inf")
        leg = start.shortest_path_distance_to(unload_land, self, "air")
        if leg is None or leg == float("inf"):
            return float("inf")
        return leg

    def _choose_transport_mode(self, units, dest_place):
        """Pick boat landing or airlift when ground troops cannot walk to dest."""
        if not units:
            return None
        unit = units[0]
        if self._unit_can_reach(unit, dest_place):
            return None
        amp = self._amphibious_transport_cost(unit, dest_place)
        air = self._airborne_transport_cost(unit, dest_place)
        amp_ok = amp < float("inf")
        air_ok = air < float("inf")
        if not amp_ok and not air_ok:
            return None
        if amp_ok and not air_ok:
            return "amphibious"
        if air_ok and not amp_ok:
            return "airborne"
        return "airborne" if air <= amp else "amphibious"

    def _ground_units_needing_transport(self, units, dest_place):
        """Units that cannot walk to dest. Does not re-run transport pathfinding per unit."""
        blocked = []
        for u in units:
            if getattr(u, "airground_type", None) != "ground" or u.speed <= 0:
                continue
            if self._unit_can_reach(u, dest_place):
                continue
            blocked.append(u)
        return blocked

    def _available_water_transports(self):
        return self._play_memo_get("water_transports", self._compute_water_transports)

    def _compute_water_transports(self):
        result = []
        for u in self.units:
            if getattr(u, "transport_capacity", 0) <= 0:
                continue
            if getattr(u, "airground_type", None) != "water":
                continue
            if u.speed <= 0 or getattr(u, "is_inside", False):
                continue
            if u.orders:
                keywords = _order_keywords(u.orders)
                if keywords & {"load", "load_all", "unload", "unload_all"}:
                    continue
                if _order_keyword(u.orders[0]) not in ("go",):
                    continue
            result.append(u)
        return result

    def _water_path_distance(self, start_place, dest_place):
        if start_place is None or dest_place is None:
            return float("inf")
        dist = start_place.shortest_path_distance_to(dest_place, self, "water")
        if dist is None or dist == float("inf"):
            return float("inf")
        return dist

    def _available_air_transports(self):
        return self._play_memo_get("air_transports", self._compute_air_transports)

    def _compute_air_transports(self):
        result = []
        for u in self.units:
            if getattr(u, "transport_capacity", 0) <= 0:
                continue
            if getattr(u, "airground_type", None) != "air":
                continue
            if u.speed <= 0 or getattr(u, "is_inside", False):
                continue
            if u.orders:
                keywords = _order_keywords(u.orders)
                if keywords & {"load", "load_all", "unload", "unload_all"}:
                    continue
                # auto_explore is interruptible: ferry when troops cannot walk.
                if _order_keyword(u.orders[0]) not in ("go", "auto_explore"):
                    continue
            result.append(u)
        return result

    def _air_path_distance(self, start_place, dest_place):
        if start_place is None or dest_place is None:
            return float("inf")
        dist = start_place.shortest_path_distance_to(dest_place, self, "air")
        if dist is None or dist == float("inf"):
            return float("inf")
        return dist

    def _order_amphibious_transport(
        self, transport, ground_units, load_land, load_water, unload_water, unload_land, final_dest
    ):
        for u in ground_units:
            u.cancel_all_orders()
            u.take_order(["go", load_land.id], forget_previous=False)
        transport.cancel_all_orders()
        transport.take_order(["go", load_water.id], forget_previous=False)
        transport.take_order(["load_all", load_land.id], forget_previous=False)
        transport.take_order(["go", unload_water.id], forget_previous=False)
        transport.take_order(["unload_all", unload_land.id], forget_previous=False)
        for u in ground_units:
            u.take_order(["go", final_dest.id], forget_previous=False)

    def _send_ground_units_amphibious(self, units, dest_place):
        if not units:
            return []
        origin = self._world_place_for_unit(units[0])
        dest_place = self._world_place_for_pathfinding(dest_place)
        if origin is None or dest_place is None:
            return []
        amphib = find_amphibious_crossing(origin, dest_place, self)
        if amphib is None:
            return []
        load_land, load_water, unload_water, unload_land = amphib
        transports = sorted(
            self._available_water_transports(),
            key=lambda t: self._water_path_distance(t.place, load_water),
        )
        if not transports:
            return []
        remaining = list(units)
        sent = []
        for transport in transports:
            if not remaining:
                break
            capacity_left = transport.transport_capacity
            inside = getattr(transport, "inside", None)
            if inside is not None:
                for o in inside.objects:
                    capacity_left -= getattr(o, "transport_volume", 1)
            batch = []
            for u in remaining:
                vol = getattr(u, "transport_volume", 1)
                if capacity_left >= vol:
                    batch.append(u)
                    capacity_left -= vol
            if not batch:
                continue
            for u in batch:
                remaining.remove(u)
            self._order_amphibious_transport(
                transport, batch, load_land, load_water, unload_water, unload_land, dest_place
            )
            sent.extend(batch)
        return sent

    def _order_airborne_transport(
        self, transport, ground_units, load_land, unload_land, final_dest
    ):
        for u in ground_units:
            u.cancel_all_orders()
            if u.place is not load_land:
                u.take_order(["go", load_land.id], forget_previous=False)
        transport.cancel_all_orders()
        transport.take_order(["go", load_land.id], forget_previous=False)
        transport.take_order(["load_all", load_land.id], forget_previous=False)
        transport.take_order(["go", unload_land.id], forget_previous=False)
        transport.take_order(["unload_all", unload_land.id], forget_previous=False)
        for u in ground_units:
            u.take_order(["go", final_dest.id], forget_previous=False)

    def _send_ground_units_airborne(self, units, dest_place):
        if not units:
            return []
        origin = self._world_place_for_unit(units[0])
        dest_place = self._world_place_for_pathfinding(dest_place)
        if origin is None or dest_place is None:
            return []
        unload_land = movement_target_for_unit(units[0], dest_place, self)
        if getattr(unload_land, "is_water", False):
            return []
        load_land = origin
        transports = sorted(
            self._available_air_transports(),
            key=lambda t: self._air_path_distance(getattr(t, "place", None), load_land),
        )
        if not transports:
            return []
        remaining = list(units)
        sent = []
        for transport in transports:
            if not remaining:
                break
            capacity_left = transport.transport_capacity
            inside = getattr(transport, "inside", None)
            if inside is not None:
                for o in inside.objects:
                    capacity_left -= getattr(o, "transport_volume", 1)
            batch = []
            for u in remaining:
                vol = getattr(u, "transport_volume", 1)
                if capacity_left >= vol:
                    batch.append(u)
                    capacity_left -= vol
            if not batch:
                continue
            for u in batch:
                remaining.remove(u)
            self._order_airborne_transport(
                transport, batch, load_land, unload_land, dest_place
            )
            sent.extend(batch)
        return sent

    def _send_ground_units_by_transport(self, units, dest_place):
        dest_place = self._world_place_for_pathfinding(dest_place)
        if dest_place is None:
            return []
        mode = self._choose_transport_mode(units, dest_place)
        if mode == "amphibious":
            return self._send_ground_units_amphibious(units, dest_place)
        if mode == "airborne":
            return self._send_ground_units_airborne(units, dest_place)
        return []

    def _send_unit_to_place(self, unit, place, used_teleportation, enemies):
        place = self._world_place_for_pathfinding(place)
        if self._world_place_for_unit(unit) is None or place is None:
            return
        move_target = movement_target_for_unit(unit, place, self)
        path = self._unit_path(unit, move_target, places=True)
        plane = path_plane(unit)
        if (
            not path
            and plane == "ground"
            and unit.speed > 0
            and getattr(unit, "airground_type", None) == "ground"
        ):
            mode = self._choose_transport_mode([unit], place)
            if mode == "amphibious" and self._send_ground_units_amphibious([unit], place):
                return
            if mode == "airborne" and self._send_ground_units_airborne([unit], place):
                return
        if not used_teleportation and len(path) > 2:
            unit.take_order(["go", path[-2].id], forget_previous=False)
            if not self._friendly_presence(place):
                for u_, a in self._cataclysm_users:
                    if u_ is unit and self._cataclysm_is_efficient(a, enemies):
                        unit.take_order(["use", a, place.id], forget_previous=False)
        for u_, a in self._summon_users:
            if u_ is unit:
                unit.take_order(["use", a, place.id], forget_previous=False)
        for u_, a in self._detector_users:
            if u_ is unit:
                unit.take_order(["use", a, place.id], forget_previous=False)
        unit.take_order(["go", move_target.id], forget_previous=False)

    def _send_units(self, units, place):
        place = self._world_place_for_pathfinding(place)
        if place is None:
            return
        units = [u for u in units if u.place != place]
        to_move = []
        for u in units:
            if (
                u.orders
                and u.orders[-1].keyword == "go"
                and getattr(u.orders[-1].target, "id", None) == place.id
            ):
                continue
            # 暴雪星际争霸等价机制：已经在执行"绑定单位句柄"攻击指令的
            # 单位**不能被普通"移动到格子"指令打断**。攻击指令一旦被
            # ``cancel_all_orders()`` 冲掉，单位就会在半路停下、掉头回家，
            # 隐形基地永远打不掉（crazyMod：空中飞船飞到 sq 5 命中一次，
            # 下一帧就被冲掉指令）。
            if self._has_handle_bound_attack(u):
                continue
            # 暴雪等价机制：正在执行**反隐形扫荡任务**的探测器也不能被
            # 普通"移动到格子"指令打断。
            #
            # crazyMod z5 / seed=5 实测（30 分钟虚拟时间，AI 反复失败）：
            # 虫族把 couveuse 升级成 pouponniere 时会**删掉旧建筑、生成
            # 一个新句柄的新建筑**，AI 手里那条"隐形建筑"的笔记
            # （按建筑 id 索引）当场失效。AI 只能靠探测器**重新侦测**才能
            # 拿到新句柄 —— 但普通进攻指令每 tick 都在把探测器从
            # "go <可疑格>" 上拉走（``cancel_all_orders()``），于是探测器
            # 在 0,0 / 0,1 / 2,1 之间来回拉锯，永远到不了可疑格。
            # 结果：可疑格表里有 0,0 / 0,1，笔记却是空的，strike units
            # 为空，pouponniere 满血 100000 活到超时。
            #
            # 暴雪的做法：侦察单位一旦被指派了任务，普通移动指令不会
            # 打断它（只有"召回基地"会）。
            if self._is_sweeping_detector(u):
                continue
            u.cancel_all_orders()
            to_move.append(u)
        if not to_move:
            return
        used_teleportation = False
        for u, a in self._teleportation_users:
            u.take_order(["use", a, place.id])
            if u.orders and not u.orders[0].is_impossible:
                used_teleportation = True
        enemies = (
            u
            for l in (self.perception, self.memory)
            for u in l
            if u.place is place and self.is_an_enemy(u)
        )
        ground_blocked = []
        for u in to_move:
            if (
                getattr(u, "airground_type", None) == "ground"
                and u.speed > 0
                and not self._unit_can_reach(u, place)
            ):
                ground_blocked.append(u)
                continue
            self._send_unit_to_place(u, place, used_teleportation, enemies)
        if ground_blocked:
            if not self._send_ground_units_by_transport(ground_blocked, place):
                for u in ground_blocked:
                    self._send_unit_to_place(u, place, used_teleportation, enemies)

    def _units_should_attack(self, units, place):
        # assert units is not None
        place = self._world_place_for_pathfinding(place)
        if place is None:
            return False
        if not self._is_powerful_enough(units, place):
            return False
        for u in units:
            if u.speed <= 0:
                continue
            if self._unit_can_reach(u, place):
                return True
            if self._unit_can_reach(u, place, avoid=True):
                return True
        ground_units = [
            u
            for u in units
            if getattr(u, "airground_type", None) == "ground" and u.speed > 0
        ]
        if ground_units and self._choose_transport_mode(ground_units, place):
            return True
        return False

    def on_unit_attacked(self, unit, attacker):
        if attacker.player in self.allied or not attacker.is_vulnerable:
            return
        if unit.orders and unit.orders[0].keyword == "auto_explore":
            # Don't react now. Constant attacks will do the job if active.
            # And the easy computer AI shouldn't be aggressive.
            return
        if unit.is_a_building:
            self._sensible_building = unit
        if attacker in self.perception:
            place = attacker.place
        else:
            # undetected attacker
            place = unit.place  # neighbors?
        if place not in self._attacked_places:
            self._attacked_places.append(place)
