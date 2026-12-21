#!/usr/bin/env python3
"""jl1 进攻时序验证：中级 AI 对一个不动的玩家。

用户报告：在 res/multi/jl1 地图上邀请一个中级电脑，
  * 开局村民会探索时，进攻时间约 8 分钟；
  * 开局村民不探索时，进攻时间约 15 分钟。
问题是这算不算 bug。

答案：是 bug。进攻触发条件是 ``_enemy_presence``（AI **亲眼看到**过敌人的
格子）。``constant_attacks 1`` 时每 tick 都会调用
``_eventually_attack(self._enemy_presence)``；当这张表是空的，
``_eventually_attack`` 会把全军分配给"守家"组，于是整支军队在基地里
原地踏步，永远不进攻。

  * 村民开局探索 → 约 1 分钟就看到敌方基地 → ``_enemy_presence`` 非空
    → 军队直奔敌方基地 → 约 8 分钟开打；
  * 村民开局不探索 → ``_enemy_presence`` 一直为空 → 全军守家不动
    → 直到别的机制（被攻击 / 敌方自己走过来）触发才动手 → 约 15 分钟。

修复：``_eventually_attack`` 在没有已知敌人位置时，退回到地图声明的
**敌方出生点**（``world.players_starts``），让军队去找敌人，而不是守家。

本脚本跑两种场景并做 A/B 对比：

  --scenario attack   给 AI 直接放一支军队，量"军队离不离开基地"
  --scenario economy  不给军队，量经济能不能活下来（人口上限死锁）

  --no-blind-attack  只跑对照组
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
    p.add_argument("--game-minutes", type=float, default=12.0)
    p.add_argument("--ai", default="intermediate")
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--mods", default="",
                   help="mod to load (empty = the default soundrts rules)")
    p.add_argument("--scenario", choices=("attack", "economy", "late"),
                   default="attack")
    p.add_argument("--army", type=int, default=8,
                   help="how many soldiers the AI starts with (attack scenario)")
    p.add_argument("--soldier", default="footman",
                   help="unit name used for the injected army")
    p.add_argument("--blind-after", type=float, default=0.0,
                   help="minutes after which the AI 'forgets' the enemy "
                        "(late scenario): mimics the case where the villagers "
                        "never explored and the AI has no idea where the "
                        "enemy is, but it does have an army")
    p.add_argument("--no-blind-attack", action="store_true",
                   help="only run the control group (fix disabled)")
    p.add_argument("--no-scout", action="store_true",
                   help="the AI villagers never explore (the user's 'no "
                        "explore' scenario)")
    p.add_argument("--report", type=Path, default=None)
    p.add_argument("--json", type=Path, default=None)
    return p.parse_args(argv)


class _StubInterface:
    def queue_srv_event(self, *args, **kwargs):
        pass

    def __getattr__(self, name):
        return lambda *a, **k: None


def run(args):
    # ``soundrts/options.py`` runs ``optparse.parse_args()`` at import time,
    # which would choke on this script's own command line. Clear argv first.
    sys.argv = [sys.argv[0] if sys.argv else "bench_jl1_attack.py"]
    import logging

    from soundrts import config
    from soundrts.definitions import rules
    from soundrts.lib.resource import res

    logging.disable(logging.WARNING)
    config.mods = args.mods
    res.set_mods(args.mods)
    res.load_rules_and_ai()
    from soundrts.world import World
    from soundrts.worldclient import DirectClient, DummyClient
    from soundrts.worldplayercomputer import Computer
    from soundrts.worldunit.worldsoldier import Soldier

    ev = {
        "first_sighting": None,
        "first_offbase_send": None,
        "first_offbase_send_size": 0,
        "first_arrival": None,
        "first_damage": None,
        "sends": 0,
        "home_only_sends": 0,
        "blinded_at": None,
    }

    orig_blind = Computer._blind_attack_targets
    if args.no_blind_attack:
        Computer._blind_attack_targets = lambda self: []

    orig_explorer = Computer._send_explorer
    if args.no_scout:
        # The user's scenario: the villagers never explore, so the AI never
        # sees the enemy base on its own.
        Computer._send_explorer = lambda self: None

    orig_send = Computer._send_units

    def send(self, units, place, *a, **kw):
        ev["sends"] += 1
        home_ids = {id(p) for p in self._home_base_places()}
        if id(place) in home_ids:
            ev["home_only_sends"] += 1
        elif ev["first_offbase_send"] is None:
            ev["first_offbase_send"] = self.world.time / 60000.0
            ev["first_offbase_send_size"] = len(list(units))
        return orig_send(self, units, place, *a, **kw)

    Computer._send_units = send

    text = args.map.read_text(encoding="utf-8")
    world = World([], args.seed)
    world._parse_map(text)
    from soundrts.lib.nofloat import PRECISION
    world.square_width = int(world.square_width * PRECISION)
    world._build_map()

    faction = rules.factions[0] if rules.factions else "britons"
    human = DirectClient("idle_human", None)
    human.faction = faction
    human.alliance = "1"
    human.interface = _StubInterface()
    cpu = DummyClient(args.ai)
    cpu.faction = faction
    cpu.alliance = "2"
    world.populate_map([human, cpu], random_starts=False, equivalents=True)
    comp = [p for p in world.players
            if getattr(p, "is_computer_player", False)][0]
    foe = [p for p in world.players if p is not comp][0]
    world.update()

    if args.scenario == "attack" and args.army > 0:
        soldier_cls = None
        for name in (args.soldier, "militia", "footman", "archer"):
            soldier_cls = rules.unit_class(name)
            if soldier_cls is not None:
                break
        if soldier_cls is None:
            raise SystemExit("no soldier unit class found in this mod")
        home = [u.place for u in comp.units
                if getattr(u, "type_name", "") in ("townhall", "town_center")][0]
        for _ in range(args.army):
            comp.add_unit(soldier_cls, home)

    enemy_squares = {
        id(u.place) for u in foe.units
        if getattr(u, "type_name", "") in ("townhall", "town_center")
    }
    foe_hp_start = sum(getattr(u, "hp", 0) for u in foe.units)

    limit_ms = int(args.game_minutes * 60 * 1000)
    blind_at_ms = int(args.blind_after * 60 * 1000) if args.blind_after else None
    series = []
    next_sample = 0
    while world.time < limit_ms:
        world.update()
        minute = world.time / 60000.0
        if blind_at_ms is not None and world.time >= blind_at_ms:
            # The AI forgets the enemy: this is the "villagers never
            # explored" state, but with an economy that already worked.
            comp._enemy_presence = []
            comp._ever_saw_enemy = False
            comp.memory = set(o for o in comp.memory
                               if not getattr(comp, "is_an_enemy", lambda x: False)(o))
            blind_at_ms = None
            ev["blinded_at"] = minute
        if ev["first_sighting"] is None and getattr(comp, "_enemy_presence", None):
            ev["first_sighting"] = minute
        if ev["first_arrival"] is None:
            for u in comp.units or ():
                if isinstance(u, Soldier) and id(u.place) in enemy_squares:
                    ev["first_arrival"] = minute
                    break
        if ev["first_damage"] is None:
            total = sum(getattr(u, "hp", 0) for u in foe.units)
            if total < foe_hp_start:
                ev["first_damage"] = minute
        if world.time >= next_sample:
            army = sum(1 for u in (comp.units or ()) if isinstance(u, Soldier))
            workers = sum(1 for u in (comp.units or ())
                          if getattr(u, "type_name", "") in
                          ("peasant", "frank_villager", "villager"))
            series.append((round(minute, 2), army, workers,
                           getattr(comp, "population", 0),
                           getattr(comp, "used_population", 0)))
            next_sample = world.time + 60000

    Computer._send_units = orig_send
    Computer._blind_attack_targets = orig_blind
    Computer._send_explorer = orig_explorer

    foe_hp_end = sum(getattr(u, "hp", 0) for u in foe.units)
    ev["enemy_hp_lost"] = foe_hp_start - foe_hp_end
    ev["final_army"] = sum(1 for u in (comp.units or ()) if isinstance(u, Soldier))
    ev["final_workers"] = sum(1 for u in (comp.units or ())
                               if getattr(u, "type_name", "") in
                               ("peasant", "frank_villager", "villager"))
    ev["series"] = series
    return ev


def main(argv=None):
    args = _parse_args(argv)
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
    sys.path.insert(0, str(_HERE))

    L = []
    results = {}
    runs = [False] if args.no_blind_attack else [True, False]
    for blind in runs:
        sub = argparse.Namespace(**vars(args))
        sub.no_blind_attack = not blind
        ev = run(sub)
        tag = "关闭修复(旧行为)" if not blind else "开启修复(新行为)"
        results[tag] = ev
        L.append("=" * 74)
        L.append(f"jl1 {args.scenario} 场景  ai={args.ai}  seed={args.seed}  "
                 f"→ {tag}")
        L.append("=" * 74)
        L.append(f"  首次看到敌人         : {ev['first_sighting']}")
        if ev.get("blinded_at") is not None:
            L.append(f"  AI 忘记敌人的时刻    : {ev['blinded_at']}")
        L.append(f"  首次向敌方派出部队   : {ev['first_offbase_send']} "
                 f"(部队数 {ev['first_offbase_send_size']})")
        L.append(f"  军队抵达敌方出生点   : {ev['first_arrival']}")
        L.append(f"  首次对敌方造成伤害   : {ev['first_damage']}")
        L.append(f"  敌方掉血             : {ev['enemy_hp_lost']}")
        L.append(f"  派兵次数 / 其中守家 : {ev['sends']} / {ev['home_only_sends']}")
        L.append(f"  结束时军队 / 工人    : {ev['final_army']} / {ev['final_workers']}")
        L.append("")
        L.append("  分钟  军队  工人  人口上限  已用")
        for s in ev["series"]:
            L.append("  " + "  ".join(str(v) for v in s))
        L.append("")

    out = "\n".join(L)
    print(out)
    if args.report:
        args.report.write_text(out, encoding="utf-8")
    if args.json:
        args.json.write_text(json.dumps(results, indent=2, default=str),
                             encoding="utf-8")
    return results


if __name__ == "__main__":
    main()
