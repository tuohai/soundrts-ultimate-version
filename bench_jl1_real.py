#!/usr/bin/env python3
"""Reproduce the jl1 attack timing through the REAL game code path.

The user runs the base ``res/multi/jl1.txt`` map (no mod) from this
workspace and reports:

  * AI villagers explore at the start  -> the computer attacks at ~8 min
  * AI villagers do NOT explore       -> the computer attacks at ~13 min

This script builds the world exactly the way the real game does
(``_MultiplayerGame``: real map loading, real triggers, ``equivalents=True``,
``random_starts`` on) and instruments the attack path so we can see:

  * when the AI first *sees* the enemy (``_enemy_presence``)
  * when ``_eventually_attack`` is called and with what target list
  * when units are actually sent off the home base
  * when the army reaches the enemy and deals damage
  * whether the blind-attack fallback is ever used
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, str(_HERE))
# ``soundrts/options.py`` runs ``optparse.parse_args()`` at import time, so
# the real command line has to be hidden from it -- but we still need it for
# our own argparse.
_REAL_ARGV = sys.argv[1:]
sys.argv = [sys.argv[0]]

import logging

from soundrts import config
from soundrts.lib.resource import res

logging.disable(logging.WARNING)
config.mods = ""
res.set_mods("")
res.load_rules_and_ai()

from soundrts.definitions import rules
from soundrts.game import TrainingGame
from soundrts.mapfile import Map
from soundrts.world import World
from soundrts.worldclient import DummyClient
from soundrts.worldplayercomputer import Computer
from soundrts.worldunit.worldsoldier import Soldier

JL1 = _HERE / "res" / "multi" / "jl1.txt"


def _parse_args(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--game-minutes", type=float, default=20.0)
    p.add_argument("--no-scout", action="store_true")
    p.add_argument("--no-blind-attack", action="store_true")
    p.add_argument("--human-scout", action="store_true",
                   help="the human player also sends a scout")
    p.add_argument("--trace", type=Path, default=None)
    return p.parse_args(argv if argv is not None else _REAL_ARGV)


def run(args):
    m = Map(str(JL1))
    game = TrainingGame(m, ["test", "intermediate"], ["human", "orc"], ["1", "2"])
    game.record_replay = False
    game.seed = args.seed
    game.world = World(game.default_triggers, args.seed)
    game.world.load_and_build_map(m)

    class _StubInterface:
        def queue_srv_event(self, *a, **k):
            pass

        def __getattr__(self, name):
            return lambda *a, **k: None

    for p in game.players:
        if not hasattr(p, "interface"):
            p.interface = _StubInterface()
    # The real multiplayer game uses random_starts (the default).
    game.world.populate_map(game.players, equivalents=True)

    comp = next(p for p in game.world.players
                if isinstance(p, Computer))
    foe = next(p for p in game.world.players if p is not comp)

    ev = {
        "first_sighting": None,
        "first_ea_call": None,
        "first_ea_places": None,
        "first_offbase_send": None,
        "first_offbase_size": 0,
        "first_arrival": None,
        "first_damage": None,
        "blind_used": 0,
        "blind_empty": 0,
        "ea_calls": 0,
        "sends": 0,
        "home_sends": 0,
        "log": [],
    }

    orig_blind = Computer._blind_attack_targets
    if args.no_blind_attack:
        Computer._blind_attack_targets = lambda self: []
    orig_explorer = Computer._send_explorer
    if args.no_scout:
        Computer._send_explorer = lambda self: None

    orig_ea = Computer._eventually_attack

    def ea(self, places, units=None):
        ev["ea_calls"] += 1
        places = list(places or ())
        if ev["first_ea_call"] is None:
            ev["first_ea_call"] = self.world.time / 60000.0
            ev["first_ea_places"] = [getattr(p, "id", p) for p in places]
        if not places:
            tgt = orig_blind(self)
            if tgt:
                ev["blind_used"] += 1
            else:
                ev["blind_empty"] += 1
        return orig_ea(self, places, units=units)

    orig_send = Computer._send_units

    def send(self, units, place, *a, **kw):
        ev["sends"] += 1
        home = {id(p) for p in self._home_base_places()}
        if id(place) in home:
            ev["home_sends"] += 1
        elif ev["first_offbase_send"] is None:
            ev["first_offbase_send"] = self.world.time / 60000.0
            ev["first_offbase_size"] = len(list(units))
        return orig_send(self, units, place, *a, **kw)

    Computer._eventually_attack = ea
    Computer._send_units = send

    enemy_squares = {
        id(u.place) for u in foe.units
        if getattr(u, "type_name", "") in ("townhall", "town_center")
    }
    foe_hp0 = sum(getattr(u, "hp", 0) for u in foe.units)
    next_log = 0

    try:
        limit = int(args.game_minutes * 60 * 1000)
        while game.world.time < limit:
            game.world.update()
            minute = game.world.time / 60000.0
            if ev["first_sighting"] is None and getattr(comp, "_enemy_presence", None):
                ev["first_sighting"] = minute
            if ev["first_arrival"] is None:
                for u in comp.units or ():
                    if isinstance(u, Soldier) and id(u.place) in enemy_squares:
                        ev["first_arrival"] = minute
                        break
            if ev["first_damage"] is None:
                if sum(getattr(u, "hp", 0) for u in foe.units) < foe_hp0:
                    ev["first_damage"] = minute
            if game.world.time >= next_log:
                ev["log"].append(
                    (round(minute, 2),
                     sum(1 for u in (comp.units or ()) if isinstance(u, Soldier)),
                     sum(1 for u in (comp.units or ())
                         if getattr(u, "type_name", "") == "peasant"),
                     len(getattr(comp, "_enemy_presence", ()) or ()),
                     ev["ea_calls"], ev["sends"], ev["blind_used"],
                     ))
                next_log = game.world.time + 60000
    finally:
        Computer._eventually_attack = orig_ea
        Computer._send_units = orig_send
        Computer._blind_attack_targets = orig_blind
        Computer._send_explorer = orig_explorer

    return ev, comp, foe


def main(argv=None):
    args = _parse_args(argv)
    L = []
    for blind in ((False,) if args.no_blind_attack else (True, False)):
        sub = argparse.Namespace(**vars(args))
        sub.no_blind_attack = not blind
        ev, comp, foe = run(sub)
        tag = "修复关闭(旧行为)" if not blind else "修复开启(新行为)"
        L.append("=" * 78)
        L.append(f"jl1 真实游戏路径  seed={args.seed}  "
                 f"scout={'关' if args.no_scout else '开'}  → {tag}")
        L.append("=" * 78)
        L.append(f"  AI 出生格          : {getattr(comp, '_map_start_square', None)}")
        L.append(f"  敌人出生格        : {getattr(foe, '_map_start_square', None)}")
        L.append(f"  盲攻目标          : "
                 f"{[getattr(t, 'id', t) for t in comp._blind_attack_targets()]}")
        L.append(f"  首次看到敌人      : {ev['first_sighting']}")
        L.append(f"  首次 _eventually_attack 调用 : {ev['first_ea_call']} "
                 f"places={ev['first_ea_places']}")
        L.append(f"  首次向敌方派出部队: {ev['first_offbase_send']} "
                 f"(部队数 {ev['first_offbase_size']})")
        L.append(f"  军队抵达敌方出生点: {ev['first_arrival']}")
        L.append(f"  首次对敌方造成伤害: {ev['first_damage']}")
        L.append(f"  _eventually_attack 调用次数 : {ev['ea_calls']}")
        L.append(f"  其中走盲攻回退    : {ev['blind_used']}  "
                 f"(回退也为空: {ev['blind_empty']})")
        L.append(f"  派兵次数/其中守家 : {ev['sends']} / {ev['home_sends']}")
        L.append("")
        L.append("  分钟 军队 村民 敌人格 ea次数 派兵 盲攻")
        for row in ev["log"]:
            L.append("  " + "  ".join(str(v) for v in row))
        L.append("")

    out = "\n".join(L)
    print(out)
    if args.trace:
        args.trace.write_text(out, encoding="utf-8")
    return out


if __name__ == "__main__":
    main()
