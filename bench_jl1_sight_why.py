#!/usr/bin/env python3
"""为什么 1.3.8.1 在 0m31s 就能看见人类？—— 逐版本定位观察者。

对每个版本：
  - 打印人类单位与 AI 单位的坐标 / 所在格
  - 找出真正满足 _is_seeing 的 AI 单位（观察者），打印其 sight_range
  - 打印该观察者的 get_observed_squares() 与 strict 版本
  - 打印人类单位所在格是否在观察者的 observed_squares 内
"""

from __future__ import annotations

import argparse
import os
import sys
import warnings
from pathlib import Path

_HERE = Path(__file__).resolve().parent
OLD_ROOT = Path(r"C:\Users\Administrator\Desktop\soundrts1.3.8.1项目\soundrts-1.3.8.1")
OLD_MAP = OLD_ROOT / "res" / "multi" / "jl1.txt"
NEW_MAP = _HERE / "res" / "multi" / "jl1.txt"


class _StubInterface:
    def queue_srv_event(self, *args, **kwargs):
        pass

    def __getattr__(self, name):
        return lambda *a, **k: None


def _build_old(seed):
    from soundrts.definitions import rules
    from soundrts.mapfile import Map
    from soundrts.world import World
    from soundrts.worldclient import DirectClient, DummyClient

    world = World([], seed)
    world.load_and_build_map(Map(str(OLD_MAP)))
    human = DirectClient("idle_human", None)
    human.faction = rules.factions[0]
    human.alliance = "1"
    human.interface = _StubInterface()
    ai = DummyClient("aggressive")
    ai.faction = rules.factions[0]
    ai.alliance = "2"
    world.populate_map([human, ai], random_starts=False)
    return world


def _build_new(seed):
    from soundrts.definitions import rules
    from soundrts.lib.nofloat import PRECISION
    from soundrts.lib.resource import res
    from soundrts.world import World
    from soundrts.worldclient import DirectClient, DummyClient

    res.load_rules_and_ai()
    world = World([], seed)
    world._parse_map(NEW_MAP.read_text(encoding="utf-8"))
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
    return world


def _probe(version, seed):
    from soundrts.worldplayercomputer import Computer

    world = _build_old(seed) if version == "old" else _build_new(seed)
    human = next(p for p in world.players if not isinstance(p, Computer))
    comp = next(p for p in world.players if isinstance(p, Computer))

    print(f"===== version={version} seed={seed} =====")
    print(f"world.square_width = {world.square_width}")
    print(f"human.allied = {[getattr(p, 'number', '?') for p in human.allied]}")
    print(f"comp.allied  = {[getattr(p, 'number', '?') for p in comp.allied]}")
    print("human units:")
    for u in human.units:
        print(
            f"   {u.type_name}#{u.id} x={u.x} y={u.y} place={u.place.id} "
            f"place.name={getattr(u.place, 'name', '?')} sight={u.sight_range}"
        )
    print("AI units:")
    for u in comp.units:
        print(
            f"   {u.type_name}#{u.id} x={u.x} y={u.y} place={u.place.id} "
            f"sight={u.sight_range}"
        )

    # 找观察者
    for u in list(human.units):
        for avp in comp.allied_vision:
            for avu in avp.units:
                try:
                    if comp._is_seeing(u):
                        print(
                            f"  !! _is_seeing TRUE: {u.type_name}#{u.id} seen by "
                            f"{avu.type_name}#{avu.id} @place={avu.place.id} "
                            f"sight_range={avu.sight_range}"
                        )
                        print(
                            "     avu.get_observed_squares() = "
                            f"{[s.id for s in avu.get_observed_squares()]}"
                        )
                        print(
                            "     avu.get_observed_squares(strict=True) = "
                            f"{[s.id for s in avu.get_observed_squares(strict=True)]}"
                        )
                        print(f"     u.place={u.place.id} in observed? {u.place in avu.get_observed_squares()}")
                except Exception as e:
                    print(f"  !! exception in _is_seeing: {e!r}")

    for _ in range(12):
        world.update()

    print("after 12 updates:")
    print(f"  comp.observed_squares = {[s.id for s in comp.observed_squares]}")
    print(f"  comp.perception human units = "
          f"{[o.type_name for o in comp.perception if getattr(o, 'player', None) is human]}")
    print(f"  comp.strictly_observed_before_squares = "
          f"{[s.id for s in comp.strictly_observed_before_squares]}")
    print()


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--version", choices=["old", "new"], default="old")
    p.add_argument("--seed", type=int, default=42)
    args = p.parse_args(argv)

    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
    if args.version == "old":
        os.chdir(OLD_ROOT)
        sys.path.insert(0, str(OLD_ROOT))
    else:
        os.chdir(_HERE)

    saved = sys.argv[:]
    sys.argv = [sys.argv[0]]
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            from soundrts import config

            config.debug_mode = 0
            _probe(args.version, args.seed)
    finally:
        sys.argv = saved
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
