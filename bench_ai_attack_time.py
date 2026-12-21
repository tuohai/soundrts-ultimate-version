#!/usr/bin/env python3
"""测量 AI 第一次进攻的时间，并对比「村民探索 / 不探索」两种开局。

用法
----
  # 同一个 seed 跑 N 次，看进攻时间的波动
  python bench_ai_attack_time.py --map res/multi/jl1.txt --ai intermediate \
      --seeds 1 2 3 4 5 --game-minutes 25

  # 强制不让村民探索（对照）
  python bench_ai_attack_time.py --ai intermediate --no-scout

  # 强制一个村民永远探索（对照）
  python bench_ai_attack_time.py --ai intermediate --force-scout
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
    p.add_argument("--seeds", type=int, nargs="+", default=[1])
    p.add_argument("--game-minutes", type=float, default=25.0)
    p.add_argument("--nb-ai", type=int, default=2)
    p.add_argument("--no-scout", action="store_true",
                   help="never let a villager explore")
    p.add_argument("--force-scout", action="store_true",
                   help="always keep one villager exploring")
    p.add_argument("--report", type=Path,
                   default=_HERE / "bench_ai_attack_time_report.txt")
    p.add_argument("--json", type=Path,
                   default=_HERE / "bench_ai_attack_time_report.json")
    return p.parse_args(argv)


class Probe:
    """Watch the AI's decisions."""

    def __init__(self):
        self.first_attack_at = None      # world time (ms)
        self.enemy_known_at = None       # world time (ms)
        self.enemy_presence_at = None    # first time _enemy_presence is non-empty
        self.first_army_at = None
        self.attack_events = []          # (time, n_units)
        self.scout_order_events = []     # (time, unit_id, keyword)
        self.goal_timeline = []          # (minute, goal)
        self.timeline = []               # (minute, event)
        self.econ = []                   # economy snapshots
        self.next_econ_sample = 0
        self.first_commit_at = None      # first _send_units call
        self.commit_events = []
        self.defend_events = []
        self.commit_trace = []
        self.ea_log = []
        self.order_timeline = []
        self.next_order_sample = 0
        self.best_log = []
        self.no_explore_log = []
        self.explorer_changes = []
        self.last_explorer = None
        self._patched = []

    def install(self):
        from soundrts.worldplayercomputer import Computer

        self._orig_eventually_attack = Computer._eventually_attack
        self._orig_enemy_known = Computer._enemy_is_known
        self._orig_send_explorer = Computer._send_explorer
        self._orig_utility_combat = Computer._apply_utility_combat
        self._orig_play_body = Computer._play_body
        self._orig_send_units = Computer._send_units
        self._orig_best = Computer.best_explorers

        probe = self

        def ea(self, places, units=None):
            places = list(places or ())
            n = len(units) if units is not None else len(self._idle_fighters)
            ep = list(getattr(self, "_enemy_presence", None) or ())
            if places or n:
                t = int(getattr(self.world, "time", 0) or 0)
                probe.ea_log.append((round(t / 60000.0, 3), n, len(places),
                                     len(ep), len(self._idle_fighters),
                                     len(list(getattr(self, "units", ()) or ()))))
            if n and places:
                t = int(getattr(self.world, "time", 0) or 0)
                if probe.first_attack_at is None:
                    probe.first_attack_at = t
                probe.attack_events.append((t, n, len(places), len(ep)))
            return probe._orig_eventually_attack(self, places, units=units)

        def su(self, units, place):
            # The AI actually commits units to a place -> this is what the
            # player sees as "the attack".
            units = list(units or ())
            if units:
                # Is the destination an enemy spot (enemy unit/building)?
                enemy_here = False
                for l in (getattr(self, "perception", ()) or (),
                          getattr(self, "memory", ()) or ()):
                    try:
                        if getattr(l, "place", None) is place and \
                                self.is_an_enemy(l):
                            enemy_here = True
                            break
                    except Exception:
                        pass
                t = int(getattr(self.world, "time", 0) or 0)
                if enemy_here:
                    if probe.first_commit_at is None:
                        probe.first_commit_at = t
                        import traceback
                        probe.commit_trace = [
                            ln.strip() for ln in
                            traceback.format_stack()[-6:]
                        ]
                    probe.commit_events.append((t, len(units)))
                else:
                    probe.defend_events.append((t, len(units)))
            return probe._orig_send_units(self, units, place)

        def ek(self):
            known = probe._orig_enemy_known(self)
            if known and probe.enemy_known_at is None:
                probe.enemy_known_at = int(getattr(self.world, "time", 0) or 0)
                probe.timeline.append(
                    (round(probe.enemy_known_at / 60000.0, 2), "enemy_known"))
            return known

        def se(self):
            probe.scout_order_events.append(
                (int(getattr(self.world, "time", 0) or 0), len(self.units))
            )
            res = probe._orig_send_explorer(self)
            # After the call: does ANY unit have auto_explore as HEAD order?
            heads = [(getattr(u, "type_name", "?"),
                      u.orders[0].keyword if u.orders else None)
                     for u in (getattr(self, "units", ()) or ())]
            exploring = [h[0] for h in heads if h[1] == "auto_explore"]
            flagged = [getattr(u, "type_name", "?")
                       for u in (getattr(self, "units", ()) or ())
                       if getattr(u, "_is_scout", False)]
            if not exploring or not flagged:
                probe.no_explore_log.append({
                    "t": round(getattr(self.world, "time", 0) / 60000.0, 3),
                    "exploring": exploring,
                    "flagged": flagged,
                    "heads": heads,
                })
            elif probe.last_explorer != exploring:
                probe.last_explorer = exploring
                probe.explorer_changes.append({
                    "t": round(getattr(self.world, "time", 0) / 60000.0, 3),
                    "exploring": exploring,
                    "flagged": flagged,
                })
            return res

        def be(self):
            # best_explorers() decides WHO explores.  Log the choice and the
            # reason the explorer may be skipped.
            cands = probe._orig_best(self)
            probe.best_log.append({
                "t": round(getattr(self.world, "time", 0) / 60000.0, 3),
                "n_cand": len(cands),
                "top": (getattr(cands[0], "type_name", "?")
                        if cands else None),
                "enemy_known": self._enemy_is_known(),
                "explorers": [getattr(u, "type_name", "?") for u in
                              (getattr(self, "units", ()) or ())
                              if u.orders and u.orders[0].keyword
                              == "auto_explore"],
            })
            return cands

        def uc(self):
            probe.goal_timeline.append(
                (round(getattr(self.world, "time", 0) / 60000.0, 2),
                 getattr(self, "_utility_goal", None))
            )
            return probe._orig_utility_combat(self)

        def pb(self):
            t = int(getattr(self.world, "time", 0) or 0)
            ep = getattr(self, "_enemy_presence", None)
            if ep and probe.enemy_presence_at is None:
                probe.enemy_presence_at = t
                probe.timeline.append(
                    (round(t / 60000.0, 2), "enemy_presence"))
            # order timeline: who is doing what, every 2 s
            if t >= probe.next_order_sample:
                probe.next_order_sample = t + 2000
                rows = []
                for u in (getattr(self, "units", ()) or ()):
                    kw = None
                    if u.orders:
                        kw = u.orders[0].keyword
                    rows.append("%s:%s%s" % (
                        getattr(u, "type_name", "?"),
                        kw or "-",
                        "*" if getattr(u, "_is_scout", False) else ""))
                probe.order_timeline.append(
                    (round(t / 60000.0, 2), " ".join(sorted(rows))))
            # economy snapshot every 30 s of game time
            if t >= probe.next_econ_sample:
                probe.next_econ_sample = t + 30000
                n_peas = sum(1 for u in (getattr(self, "_workers", ()) or ()))
                by_type = {}
                for u in (getattr(self, "units", ()) or ()):
                    tn = getattr(u, "type_name", "?")
                    by_type[tn] = by_type.get(tn, 0) + 1
                plan = getattr(self, "_plan", ()) or ()
                ln = getattr(self, "_line_nb", None)
                line_txt = plan[ln].strip() if (
                    isinstance(plan, (list, tuple)) and ln is not None
                    and 0 <= ln < len(plan)) else "?"
                probe.econ.append({
                    "min": round(t / 60000.0, 2),
                    "peasant": n_peas,
                    "line": ln,
                    "line_txt": line_txt,
                    "pop": (getattr(self, "population", None),
                            getattr(self, "used_population", None)),
                    "types": {k: v for k, v in by_type.items() if v},
                    "res": [round(r / 1000.0) for r in
                            (getattr(self, "resources", None) or ())[:3]],
                    "explorers": sum(
                        1 for u in (getattr(self, "units", ()) or ())
                        if u.orders and u.orders[0].keyword == "auto_explore"),
                    "enemy_known": self._enemy_is_known(),
                    "scout_flag": sum(
                        1 for u in (getattr(self, "units", ()) or ())
                        if getattr(u, "_is_scout", False)),
                })
            return probe._orig_play_body(self)

        Computer._eventually_attack = ea
        Computer._enemy_is_known = ek
        Computer._send_explorer = se
        Computer._apply_utility_combat = uc
        Computer._play_body = pb
        Computer._send_units = su
        Computer.best_explorers = be
        self._patched = [
            (Computer, "_eventually_attack", self._orig_eventually_attack),
            (Computer, "_enemy_is_known", self._orig_enemy_known),
            (Computer, "_send_explorer", self._orig_send_explorer),
            (Computer, "_apply_utility_combat", self._orig_utility_combat),
            (Computer, "_play_body", self._orig_play_body),
            (Computer, "_send_units", self._orig_send_units),
            (Computer, "best_explorers", self._orig_best),
        ]

    def remove(self):
        for cls, name, orig in self._patched:
            setattr(cls, name, orig)
        self._patched = []


def _run_one(ai_type, seed, args):
    from soundrts.definitions import rules
    from soundrts.lib.resource import res
    from soundrts.world import World
    from soundrts.worldclient import DummyClient

    if args.mods:
        res.set_mods(args.mods)
    res.load_rules_and_ai()

    probe = Probe()
    probe.install()

    # --- the experimental switches -------------------------------------
    from soundrts.worldplayercomputer import Computer

    if args.no_scout:
        Computer._send_explorer = lambda self: None

    orig_best = Computer.best_explorers
    if args.force_scout:
        def best(self):
            workers = [u for u in self.units
                       if getattr(self, "check_type", None) and
                       self.check_type(u, self._primary_worker_type_name())]
            if workers:
                return workers[:1]
            return orig_best(self)
        Computer.best_explorers = best

    try:
        text = args.map.read_text(encoding="utf-8")
        world = World([], seed)
        world._parse_map(text)
        from soundrts.lib.nofloat import PRECISION
        world.square_width = int(world.square_width * PRECISION)
        world._build_map()

        clients = []
        # Player 0: the AI under test.  Player 1: a passive human opponent
        # (never issues orders) so the AI has a real enemy to discover.
        c = DummyClient(ai_type)
        c.faction = rules.factions[0]
        c.alliance = "1"
        clients.append(c)
        if args.nb_ai > 1:
            c2 = DummyClient(ai_type)
            c2.faction = rules.factions[0]
            c2.alliance = "2"
            clients.append(c2)
        world.populate_map(clients, random_starts=False)

        limit = int(args.game_minutes * 60 * 1000)
        while world.time < limit:
            world.update()
    finally:
        probe.remove()

    def _m(ms):
        return None if ms is None else round(ms / 60000.0, 2)

    armies = []
    for pl in world.players:
        if getattr(pl, "is_computer_player", False):
            n = sum(1 for u in (getattr(pl, "units", ()) or ())
                    if type(u).__name__ != "peasant")
            armies.append(n)

    return {
        "seed": seed,
        "ai_type": ai_type,
        "no_scout": args.no_scout,
        "force_scout": args.force_scout,
        "game_minutes": round(world.time / 60000.0, 2),
        "first_attack_min": _m(probe.first_attack_at),
        "enemy_known_min": _m(probe.enemy_known_at),
        "enemy_presence_min": _m(probe.enemy_presence_at),
        "timeline": probe.timeline,
        "goals": probe.goal_timeline[:40],
        "attack_events": [(round(t / 60000.0, 2), n, np, nep)
                           for t, n, np, nep in probe.attack_events[:12]],
        "econ": probe.econ,
        "first_commit_min": _m(probe.first_commit_at),
        "commit_trace": probe.commit_trace,
        "ea_log": probe.ea_log[:40],
        "order_timeline": probe.order_timeline[:40],
        "best_log": probe.best_log[:30],
        "no_explore_log": probe.no_explore_log[:10],
        "explorer_changes": probe.explorer_changes[:20],
        "commit_events": [(round(t / 60000.0, 2), n)
                          for t, n in probe.commit_events[:10]],
        "defend_events": [(round(t / 60000.0, 2), n)
                          for t, n in probe.defend_events[:6]],
        "final_army": armies,
    }


def main(argv=None):
    args = _parse_args(argv)
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
    sys.path.insert(0, str(_HERE))
    _argv0 = sys.argv[0] if sys.argv else "bench_ai_attack_time.py"
    sys.argv = [_argv0]

    results = []
    for seed in args.seeds:
        r = _run_one(args.ai, seed, args)
        results.append(r)
        print(f"[seed {seed}] first_attack={r['first_attack_min']} min  "
              f"enemy_known={r['enemy_known_min']} min  army={r['final_army']}",
              flush=True)

    lines = ["=" * 70, "AI FIRST-ATTACK TIME (map %s, ai %s)"
             % (args.map.name, args.ai), "=" * 70]
    for r in results:
        lines.append(f"  seed {r['seed']:>4}: first_attack="
                     f"{r['first_attack_min']} min  "
                     f"enemy_known={r['enemy_known_min']} min  "
                     f"army={r['final_army']}")
    text = "\n".join(lines)
    print("")
    print(text)
    args.report.write_text(text, encoding="utf-8")
    args.json.write_text(json.dumps(results, indent=2, default=str), encoding="utf-8")
    print(f"\nwrote {args.report} and {args.json}")


if __name__ == "__main__":
    main()
