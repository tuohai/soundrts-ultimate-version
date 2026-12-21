#!/usr/bin/env python3
"""复现用户在 res/multi/jl1 上遇到的现象：中级电脑的进攻时间会波动。

场景与用户一致：
  * 玩家 0 = 真人（DirectClient，从不下达指令）
  * 玩家 1 = 中级电脑（DummyClient("intermediate")）
  * 地图 res/multi/jl1.txt

测量：
  * 电脑第一次看到真人基地的时刻（enemy_seen）
  * 电脑第一次进攻的时刻（first_attack）
  * 侦察兵的行进轨迹（explorer_trace）：是否一直在原地抖动
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
DEFAULT_MAP = _HERE / "res" / "multi" / "jl1.txt"


def _parse_args(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--map", type=Path, default=DEFAULT_MAP)
    p.add_argument("--ai", default="intermediate")
    p.add_argument("--mods", default="")
    p.add_argument("--seeds", type=int, nargs="+", default=[42, 43, 44, 45, 46])
    p.add_argument("--game-minutes", type=float, default=25.0)
    p.add_argument("--report", type=Path,
                   default=_HERE / "bench_jl1_attack_variance_report.txt")
    p.add_argument("--json", type=Path,
                   default=_HERE / "bench_jl1_attack_variance_report.json")
    p.add_argument("--random-starts", action="store_true",
                   help="shuffle which square each player gets")
    p.add_argument("--swap", action="store_true",
                   help="put the AI on the FIRST starting square")
    p.add_argument("--no-scout", action="store_true",
                   help="the AI never sends anybody to auto_explore")
    p.add_argument("--force-scout", action="store_true",
                   help="always keep one worker on auto_explore")
    p.add_argument("--anchor-townhall", action="store_true",
                   help="EXPERIMENT: anchor new buildings on the town center")
    p.add_argument("--reserve-startup", action="store_true",
                   help="EXPERIMENT: keep 5 wood for a house when pop-capped")
    p.add_argument("--wood-priority", action="store_true",
                   help="EXPERIMENT: wood outranks gold when pop-capped and wood<5")
    p.add_argument("--force-branch", default=None,
                   help="EXPERIMENT: force the opening branch label")
    p.add_argument("--housing-wood", action="store_true",
                   help="EXPERIMENT: chop wood when pop-capped and wood < house cost")
    p.add_argument("--house-wood-priority", action="store_true",
                   help="EXPERIMENT: wood outranks gold when a house is unaffordable")
    return p.parse_args(argv)


class _StubInterface:
    def queue_srv_event(self, *args, **kwargs):
        pass

    def __getattr__(self, name):
        return lambda *a, **k: None


def _run_one(ai_type, seed, args):
    from soundrts.definitions import rules
    from soundrts.lib.nofloat import PRECISION as P
    from soundrts.lib.resource import res
    from soundrts.world import World
    from soundrts.worldclient import DirectClient, DummyClient
    from soundrts.worldplayercomputer import Computer

    if args.mods:
        res.set_mods(args.mods)
    res.load_rules_and_ai()

    faction = rules.factions[0] if rules.factions else "human_faction"
    world = World([], seed)
    world._parse_map(args.map.read_text(encoding="utf-8"))
    world.square_width = int(world.square_width * P)
    world._build_map()

    human = DirectClient("idle_human", None)
    human.faction = faction
    human.alliance = "1"
    human.interface = _StubInterface()
    cpu = DummyClient(ai_type)
    cpu.faction = faction
    cpu.alliance = "2"
    clients = [cpu, human] if args.swap else [human, cpu]
    world.populate_map(clients, random_starts=args.random_starts)
    players = list(world.players)
    if args.swap:
        hp, comp = players[1], players[0]
    else:
        hp, comp = players[0], players[1]

    enemy_seen = None
    first_attack = None
    first_army_at = None
    trace = []
    next_trace = 0
    power_log = []
    army_log = []
    first_barracks = []
    get_log = []
    cargo_log = []
    ratio_log = []
    bots_log = []

    orig_ea = Computer._eventually_attack
    orig_send_units = Computer._send_units
    orig_power = Computer._is_powerful_enough

    if args.no_scout:
        Computer._send_explorer = lambda self: None
    if args.force_scout:
        _orig_best = Computer.best_explorers

        def _best(self):
            workers = [u for u in self.units
                       if getattr(u, "type_name", "") == "peasant"]
            if workers:
                return workers[:1]
            return _orig_best(self)
        Computer.best_explorers = _best

    def power(self, units, place):
        ok = orig_power(self, units, place)
        menace = 0
        try:
            menace = self.enemy_menace(place)
        except Exception:
            pass
        if len(power_log) < 400:
            power_log.append((
                round(world.time / 60000.0, 2),
                len(units),
                sum(getattr(u, "menace", 0) or 0 for u in units
                    if getattr(u, "speed", 0) > 0),
                menace,
                self._attack_ratio,
                bool(ok)))
        return ok

    def ea(self, places, units=None):
        nonlocal first_attack
        places = list(places or ())
        n = len(units) if units is not None else len(self._idle_fighters)
        if n and places and first_attack is None:
            first_attack = int(world.time)
        return orig_ea(self, places, units=units)

    orig_get = Computer.get

    def get_hook(self, nb, type):
        tname = type if isinstance(type, str) else getattr(type, "__name__", "?")
        res = orig_get(self, nb, type)
        if tname in ("footman", "archer") and len(get_log) < 500:
            get_log.append((
                round(world.time / 60000.0, 2),
                tname, nb, bool(res),
                [round(r / 1000.0) for r in list(self.resources)[:3]],
                self.nb(tname),
                self.available_population, self.used_population,
                self.nb("barracks"), self.nb("house"), self.nb("townhall"),
                self.nb("peasant")))
        return res
    Computer.get = get_hook

    orig_ratio = Computer._resource_need_ratio

    def ratio_hook(self, idx):
        r = orig_ratio(self, idx)
        if len(ratio_log) < 400:
            ratio_log.append((
                round(world.time / 60000.0, 2), idx, round(r, 2),
                [round(x / 1000.0) for x in list(self.resources)[:3]],
                self.nb("peasant"),
                bool(self._keep_lumberjacks())))
        return r
    Computer._resource_need_ratio = ratio_hook

    orig_bots = Computer.build_or_train_or_upgradeto_or_summon

    def bots_hook(self, type, nb=1):
        before = list(self.resources)
        res = orig_bots(self, type, nb)
        after = list(self.resources)
        name = getattr(type, "type_name", None) or getattr(type, "__name__", "?")
        if before != after and len(bots_log) < 300:
            bots_log.append((
                round(world.time / 60000.0, 2), name, nb,
                [round(b / 1000.0) for b in before[:3]],
                [round(a / 1000.0) for a in after[:3]]))
        return res
    Computer.build_or_train_or_upgradeto_or_summon = bots_hook

    if args.house_wood_priority:
        # EXPERIMENT: if the AI needs a house (population is about to be
        # capped) and it cannot afford it because of the wood, then wood
        # must outrank gold.  Gold stays at ratio -2.0 forever because the
        # get line always wants gold units, so wood never gets collected.
        orig_ratio3 = Computer._resource_need_ratio

        def ratio3(self, idx):
            r = orig_ratio3(self, idx)
            if idx != 1:
                return r
            res = list(self.resources)
            wood = res[1] if len(res) > 1 else 0
            houses = self._housing_type_names()
            for h in houses:
                hc = rules.unit_class(h)
                if hc is None:
                    continue
                cost = getattr(hc, "cost", None) or ()
                if len(cost) > 1 and cost[1] > 0 and wood < cost[1]:
                    # A house is affordable-with-gold but short on wood.
                    if len(res) > 0 and res[0] >= (cost[0] or 0):
                        return -3.5
            return r
        Computer._resource_need_ratio = ratio3

    if args.housing_wood:
        # EXPERIMENT: _ensure_housing gives up silently when it cannot afford
        # the house.  Nothing ever asks the workers to chop the wood for it.
        orig_eh = Computer._ensure_housing

        def eh_hook(self, min_headroom=2):
            res = orig_eh(self, min_headroom)
            if not res:
                houses = self._housing_type_names()
                for h in houses:
                    hc = rules.unit_class(h)
                    if hc is None:
                        continue
                    cost = getattr(hc, "cost", None) or ()
                    missing = self.missing_resources(cost)
                    if missing:
                        self._send_workers_toward_resources(missing)
                        break
            return res
        Computer._ensure_housing = eh_hook

    if args.force_branch:
        # EXPERIMENT: force the opening branch instead of goto_random.
        orig_follow = Computer._follow_plan

        def follow_fixed(self):
            try:
                line = self._plan[self._line_nb]
            except Exception:
                return orig_follow(self)
            if line.startswith("goto_random very_early_rush"):
                self._line_nb = self._plan.index(
                    "label " + args.force_branch)
                return
            return orig_follow(self)
        Computer._follow_plan = follow_fixed

    if args.wood_priority:
        # EXPERIMENT: when the population is capped and there is no wood at
        # all, wood must outrank gold (a house costs 5 wood).
        orig_ratio2 = Computer._resource_need_ratio

        def ratio2(self, idx):
            r = orig_ratio2(self, idx)
            if idx == 1 and self._population_headroom() <= 0:
                res = list(self.resources)
                if len(res) > 1 and res[1] < 5:
                    return -4.0
            return r
        Computer._resource_need_ratio = ratio2

    if args.anchor_townhall:
        orig_anchor = Computer._build_anchor_place

        def anchor_tc(self, building_type):
            from soundrts.worldplayercomputer_sc_build import townhall_place
            tc = townhall_place(self)
            return tc if tc is not None else orig_anchor(self, building_type)
        Computer._build_anchor_place = anchor_tc

    if args.reserve_startup:
        # EXPERIMENT: refuse to spend the last of the gold/wood on a
        # production building while the population is capped (no housing).
        orig_build = Computer.build_or_train_or_upgradeto_or_summon

        def build_guard(self, type, nb=1):
            if getattr(self, "_reserve_guard", None) is None:
                self._reserve_guard = True
            cost = getattr(type, "cost", None) or ()
            pop_blocked = self._population_headroom() <= 0
            if pop_blocked and len(cost) > 1 and cost[1] > 0:
                res = list(self.resources)
                if len(res) > 1 and res[1] - cost[1] < 5:
                    # Not enough wood left for a house: keep chopping.
                    self._send_workers_toward_resources([1])
                    return False
            return orig_build(self, type, nb)
        Computer.build_or_train_or_upgradeto_or_summon = build_guard

    def su(self, units, place):
        nonlocal first_attack
        units = list(units or ())
        if units and first_attack is None:
            for l in (self.perception, self.memory):
                for o in l:
                    try:
                        if getattr(o, "place", None) is place and \
                                self.is_an_enemy(o):
                            first_attack = int(world.time)
                            break
                    except Exception:
                        pass
        return orig_send_units(self, units, place)

    Computer._eventually_attack = ea
    Computer._send_units = su
    Computer._is_powerful_enough = power
    try:
        limit = int(args.game_minutes * 60 * 1000)
        while world.time < limit:
            world.update()
            if enemy_seen is None:
                for o in comp.perception:
                    if getattr(o, "player", None) is hp:
                        enemy_seen = world.time
                        break
            if world.time >= next_trace:
                next_trace = world.time + 10000
                rows = []
                army = []
                for u in list(comp.units):
                    tn = getattr(u, "type_name", "?")
                    kw = u.orders[0].keyword if u.orders else None
                    pl = getattr(u, "place", None)
                    pos = None
                    if pl is not None:
                        pos = (getattr(pl, "x", None), getattr(pl, "y", None))
                    rows.append("%s:%s@%s%s" % (
                        tn, kw or "-", pos,
                        "*" if getattr(u, "_is_scout", False) else ""))
                    if tn not in ("peasant", "townhall", "house", "barracks",
                                  "farm", "buildingsite", "lumbermill"):
                        army.append("%s(m=%s)" % (tn, getattr(u, "menace", 0)))
                army_log.append((round(world.time / 60000.0, 2),
                                 " ".join(army) or "-"))
                cargo = []
                for u in list(comp.units):
                    if getattr(u, "type_name", "") != "peasant":
                        continue
                    c = getattr(u, "cargo", None)
                    cargo.append("%s|%s|%s" % (
                        (c[0] if c else "-"),
                        (c[1] if c else "-"),
                        (u.orders[0].keyword if u.orders else "-")))
                cargo_log.append((round(world.time / 60000.0, 2),
                                  " ".join(cargo)))
                for u in list(comp.units):
                    if getattr(u, "type_name", "") == "barracks" and \
                            "barracks" not in first_barracks:
                        first_barracks.append((
                            round(world.time / 60000.0, 2),
                            (getattr(u.place, "x", None),
                             getattr(u.place, "y", None))))
                plan = getattr(comp, "_plan", ()) or ()
                ln = getattr(comp, "_line_nb", None)
                line_txt = plan[ln].strip() if (
                    isinstance(plan, (list, tuple)) and ln is not None
                    and 0 <= ln < len(plan)) else "?"
                res = list(getattr(comp, "resources", None) or ())
                army_log[-1] = (
                    round(world.time / 60000.0, 2),
                    "army=[%s] pea=%d res(g,w,f)=%s line=%d '%s' pop=%s/%s"
                    % ((" ".join(army) or "-"),
                       sum(1 for u in list(comp.units)
                           if getattr(u, "type_name", "") == "peasant"),
                       [round(r / 1000.0) for r in res[:3]],
                       ln if ln is not None else -1,
                       line_txt[:26],
                       getattr(comp, "used_population", None),
                       getattr(comp, "population", None)))
                # What deposits does the AI know about, and how much is left?
                from soundrts.worldresource import Deposit as _Dep
                deps = []
                for o in list(comp.perception) + list(comp.memory):
                    if not isinstance(o, _Dep):
                        continue
                    ri = comp._deposit_resource_index(o)
                    pl = getattr(o, "place", None)
                    deps.append("%s@%s q=%s" % (
                        ri, (getattr(pl, "x", None), getattr(pl, "y", None))
                        if pl is not None else None,
                        getattr(o, "qty", None)))
                army_log[-1] = (army_log[-1][0], army_log[-1][1] +
                                " deps=[" + ",".join(sorted(set(deps))) + "]")
                trace.append((round(world.time / 60000.0, 2), " ".join(rows)))
    finally:
        Computer._eventually_attack = orig_ea
        Computer._send_units = orig_send_units
        Computer._is_powerful_enough = orig_power

    def _m(ms):
        return None if ms is None else round(ms / 60000.0, 2)

    return {
        "seed": seed,
        "enemy_seen_min": _m(enemy_seen),
        "first_attack_min": _m(first_attack),
        "trace": trace,
        "army_log": army_log,
        "power_log": power_log,
        "first_barracks": first_barracks,
        "get_log": get_log,
        "cargo_log": cargo_log,
        "ratio_log": ratio_log,
        "bots_log": bots_log,
    }


def main(argv=None):
    args = _parse_args(argv)
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
    sys.path.insert(0, str(_HERE))
    sys.argv = [sys.argv[0] if sys.argv else "bench_jl1_attack_variance.py"]

    results = []
    for seed in args.seeds:
        r = _run_one(args.ai, seed, args)
        results.append(r)
        print(f"[seed {seed}] enemy_seen={r['enemy_seen_min']} min  "
              f"first_attack={r['first_attack_min']} min", flush=True)

    lines = ["=" * 74,
             "jl1 中级电脑：侦察 vs 进攻时间（真人 vs intermediate）",
             "=" * 74]
    for r in results:
        lines.append(f"  seed {r['seed']:>4}: enemy_seen="
                     f"{r['enemy_seen_min']} min   "
                     f"first_attack={r['first_attack_min']} min")
    seen = [r["enemy_seen_min"] for r in results
            if r["enemy_seen_min"] is not None]
    att = [r["first_attack_min"] for r in results
           if r["first_attack_min"] is not None]
    if seen:
        lines.append(f"  enemy_seen  : min={min(seen)} max={max(seen)} "
                     f"spread={round(max(seen) - min(seen), 2)} min")
    if att:
        lines.append(f"  first_attack: min={min(att)} max={max(att)} "
                     f"spread={round(max(att) - min(att), 2)} min")
    text = "\n".join(lines)
    print()
    print(text)
    args.report.write_text(text, encoding="utf-8")
    args.json.write_text(json.dumps(results, indent=2, default=str),
                         encoding="utf-8")
    print(f"\nwrote {args.report}")


if __name__ == "__main__":
    main()
