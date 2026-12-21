#!/usr/bin/env python3
"""对照实验：探索目标选取策略 → aoe2 jl1 时代升级时间 + res jl1 进攻时间。

策略:
  base     现状（per-frame strictly_observed_squares + 游标）
  cum      累积 strictly_observed_before_squares（1.3.8.1 语义）
  frontier 累积集合 + 只取"已探索区域的邻接边界"（不远离基地）
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.chdir(_HERE)


class _StubInterface:
    def queue_srv_event(self, *a, **k):
        pass

    def __getattr__(self, name):
        return lambda *a, **k: None


def _install(strategy):
    from soundrts.worldunit.worldcreature import Creature

    if strategy == "base":
        return

    def _cum(self, max_n: int = 10):
        player = self.player
        observed = player.strictly_observed_before_squares
        return [p for p in player.world.squares if p not in observed][:max_n]

    def _frontier(self, max_n: int = 10):
        player = self.player
        observed = player.strictly_observed_before_squares
        obs_ids = {id(s) for s in observed}
        cand = [p for p in player.world.squares if id(p) not in obs_ids]
        if not cand:
            return []
        # 边界优先：与已探索格相邻
        frontier = []
        for p in cand:
            try:
                nb = p.neighbors
            except Exception:
                nb = ()
            if any(id(n) in obs_ids for n in nb):
                frontier.append(p)
                if len(frontier) >= max_n:
                    return frontier
        return (frontier + cand)[:max_n]

    def _near(self, max_n: int = 10):
        """累积集合 + 按离当前单位距离排序：就近探索，不远离基地。"""
        player = self.player
        observed = player.strictly_observed_before_squares
        cand = [p for p in player.world.squares if p not in observed]
        if not cand:
            return []
        from soundrts.lib.nofloat import square_of_distance

        cand.sort(key=lambda p: square_of_distance(self.x, self.y, p.x, p.y))
        return cand[:max_n]

    def _near_cum(self, max_n: int = 10):
        """累积集合 + 就近，但排除已观察过的相邻格（避免贴边抖动）。"""
        player = self.player
        observed = player.strictly_observed_before_squares
        cand = [p for p in player.world.squares if p not in observed]
        if not cand:
            return []
        from soundrts.lib.nofloat import square_of_distance

        cand.sort(key=lambda p: square_of_distance(self.x, self.y, p.x, p.y))
        return cand[:max_n]

    def _near_random(self, max_n: int = 10):
        """累积集合 + 就近 + 随机打乱同距离组：既就近又不会永远挑同一格。"""
        player = self.player
        observed = player.strictly_observed_before_squares
        cand = [p for p in player.world.squares if p not in observed]
        if not cand:
            return []
        from soundrts.lib.nofloat import square_of_distance

        cand.sort(key=lambda p: square_of_distance(self.x, self.y, p.x, p.y))
        head = cand[: max_n * 3]
        return player.world.random.sample(head, len(head))[:max_n]

    def _visited(self, max_n: int = 10):
        """只排除本单位亲自站过的格（per-unit visited）。其余语义不动。"""
        player = self.player
        visited = getattr(self, "_visited_squares", None)
        if visited is None:
            visited = set()
            self._visited_squares = visited
        cur = getattr(self, "place", None)
        if cur is not None:
            visited.add(id(cur))
        result = []
        for p in player.world.squares:
            if id(p) in visited:
                continue
            result.append(p)
            if len(result) >= max_n:
                return result
        return result

    def _visited_cum(self, max_n: int = 10):
        """累积视野 + 排除本单位去过的格。"""
        player = self.player
        observed = player.strictly_observed_before_squares
        visited = getattr(self, "_visited_squares", None)
        if visited is None:
            visited = set()
            self._visited_squares = visited
        cur = getattr(self, "place", None)
        if cur is not None:
            visited.add(id(cur))
        result = []
        for p in player.world.squares:
            if id(p) in visited:
                continue
            if p not in observed:
                result.append(p)
                if len(result) >= max_n:
                    return result
        return result

    def _cum_visited(self, max_n: int = 10):
        """累积视野 + 排除本单位去过的格（不去掉 visited 之外的所有格）。"""
        player = self.player
        observed = player.strictly_observed_before_squares
        visited = getattr(self, "_visited_squares", None)
        if visited is None:
            visited = set()
            self._visited_squares = visited
        cur = getattr(self, "place", None)
        if cur is not None:
            visited.add(id(cur))
        result = []
        for p in player.world.squares:
            if id(p) in visited:
                continue
            if p not in observed:
                result.append(p)
                if len(result) >= max_n:
                    return result
        return result

    def _random_cum(self, max_n: int = 10):
        """1.3.8.1 的确切语义：累积未观察集合 + random.sample 打乱。"""
        player = self.player
        observed = player.strictly_observed_before_squares
        result = [p for p in player.world.squares if p not in observed]
        result = player.world.random.sample(result, len(result))
        return result[:max_n]

    _TABLE = {
        "cum": _cum,
        "frontier": _frontier,
        "near": _near,
        "near_cum": _near_cum,
        "near_random": _near_random,
        "visited": _visited,
        "visited_cum": _visited_cum,
        "cum_visited": _cum_visited,
        "random_cum": _random_cum,
    }
    Creature._pick_unknown_squares = _TABLE[strategy]


def _fmt(ms):
    if ms is None:
        return "-"
    s = ms / 1000.0
    return f"{int(s // 60)}m{s % 60:04.1f}s"


def run_res(seed, limit_ms):
    from soundrts.definitions import rules
    from soundrts.lib.nofloat import PRECISION
    from soundrts.lib.resource import res
    from soundrts.world import World
    from soundrts.worldclient import DirectClient, DummyClient
    from soundrts.worldplayercomputer import Computer

    res.load_rules_and_ai()
    world = World(
        [
            ("players", ["no_enemy_player_left"], ["victory"]),
            ("players", ["no_building_left"], ["defeat"]),
            ("computers", ["no_unit_left"], ["defeat"]),
        ],
        seed,
    )
    world._parse_map((_HERE / "res" / "multi" / "jl1.txt").read_text(encoding="utf-8"))
    world.square_width = int(world.square_width * PRECISION)
    world._build_map()
    human = DirectClient("idle_human", None)
    human.faction = rules.factions[0]
    human.alliance = "1"
    human.interface = _StubInterface()
    ai = DummyClient("intermediate")
    ai.faction = rules.factions[0]
    ai.alliance = "2"
    world.populate_map([human, ai], random_starts=False)

    hp = next(pl for pl in world.players if not isinstance(pl, Computer))
    comp = next(pl for pl in world.players if isinstance(pl, Computer))
    disc = enter = defeat = None
    hp0 = {u.id: getattr(u, "hp", 0) for u in list(hp.units)}
    for _ in range(5):
        world.update()
    while world.time < limit_ms:
        world.update()
        if disc is None:
            for o in comp.perception:
                if getattr(o, "player", None) is hp:
                    disc = world.time
                    break
        cur = {u.id: getattr(u, "hp", 0) for u in list(hp.units)}
        if enter is None and any(
            getattr(u, "type_name", "") not in ("peasant", "worker")
            and not getattr(u, "is_a_building", False)
            and u.place is hp.units[0].place
            for u in comp.units
        ):
            enter = world.time
        if any(uid not in cur or cur[uid] < v for uid, v in hp0.items()):
            hp0 = cur
        if hp.has_been_defeated:
            defeat = world.time
            break
    return disc, enter, defeat


def run_aoe2(seed, limit_ms):
    from soundrts import config
    from soundrts.definitions import VIRTUAL_TIME_INTERVAL, rules
    from soundrts.lib.nofloat import PRECISION as P
    from soundrts.lib.resource import res
    from soundrts.world import World
    from soundrts.worldclient import DummyClient
    from soundrts.worldplayercomputer import Computer
    from soundrts.worldunit import BuildingSite

    config.mods = "aoe2"
    res.set_mods("aoe2")
    res.load_rules_and_ai()

    text = (_HERE / "mods" / "aoe2" / "multi" / "jl1.txt").read_text(encoding="utf-8")
    world = World([], seed)
    world._parse_map(text)
    world.square_width = int(world.square_width * P)
    world._build_map()
    p1 = DummyClient("intermediate")
    p1.faction = "britons"
    p1.alliance = "1"
    p2 = DummyClient("intermediate")
    p2.faction = "franks"
    p2.alliance = "2"
    world.populate_map([p1, p2], random_starts=False, equivalents=True)

    comps = [
        p
        for p in world.players
        if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
    ]

    def has_feudal(c):
        for u in c.units:
            for o in getattr(u, "orders", ()) or ():
                if getattr(o, "keyword", None) == "advance":
                    t = getattr(o, "type", None)
                    tn = getattr(t, "__name__", None) or getattr(t, "type_name", None)
                    if tn == "feudal_age":
                        return True
        return False

    feudal = None
    ticks = int(limit_ms / VIRTUAL_TIME_INTERVAL)
    for _ in range(ticks):
        world.update()
        if feudal is None and any(has_feudal(c) for c in comps):
            feudal = world.time
            break
    return feudal


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--strategy", default="base")
    p.add_argument("--seeds", default="42,43,44,45")
    p.add_argument("--minutes", type=float, default=15.0)
    p.add_argument("--target", default="both", choices=["res", "aoe2", "both"])
    args = p.parse_args()

    saved = sys.argv[:]
    sys.argv = [sys.argv[0]]
    try:
        import logging

        logging.disable(logging.WARNING)
        from soundrts import config

        config.debug_mode = 0
        config.mods = ""
        _install(args.strategy)
        seeds = [int(x) for x in args.seeds.split(",") if x.strip()]
        limit = int(args.minutes * 60 * 1000)

        if args.target in ("res", "both"):
            print(f"--- res jl1 (strategy={args.strategy}) ---")
            rows = []
            for s in seeds:
                d, e, f = run_res(s, limit)
                rows.append((d, e, f))
                print(f"  seed={s}  disc={_fmt(d)}  enter={_fmt(e)}  defeat={_fmt(f)}")
            for i, k in enumerate(("disc", "enter", "defeat")):
                v = [r[i] for r in rows if r[i] is not None]
                if v:
                    print(f"  {k}: min={_fmt(min(v))} max={_fmt(max(v))}")
        if args.target in ("aoe2", "both"):
            print(f"--- aoe2 jl1 (strategy={args.strategy}) ---")
            for s in seeds:
                f = run_aoe2(s, limit)
                print(f"  seed={s}  feudal={_fmt(f)}")
    finally:
        sys.argv = saved


if __name__ == "__main__":
    main()
