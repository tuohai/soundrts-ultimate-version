#!/usr/bin/env python3
"""1.3.8.1：AI 第一次「看见」人类的那一刻到底是什么。

跑到 AI perception 里出现 human 单位为止，逐 300ms 打印：
  - 观察到的 human 单位（类型/坐标/所在格）
  - 到底是谁看见了它（逐个 allied_vision 单位测 _is_seeing）
  - 人类的 peasant 在不在动
"""

from __future__ import annotations

import argparse
import os
import sys
import warnings
from pathlib import Path

OLD_ROOT = Path(r"C:\Users\Administrator\Desktop\soundrts1.3.8.1项目\soundrts-1.3.8.1")
OLD_MAP = OLD_ROOT / "res" / "multi" / "jl1.txt"


class _StubInterface:
    def queue_srv_event(self, *args, **kwargs):
        pass

    def __getattr__(self, name):
        return lambda *a, **k: None


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--seed", type=int, default=42)
    args = p.parse_args(argv)

    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
    os.chdir(OLD_ROOT)
    sys.path.insert(0, str(OLD_ROOT))
    saved = sys.argv[:]
    sys.argv = [sys.argv[0]]
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            from soundrts import config

            config.debug_mode = 0
            from soundrts.definitions import rules
            from soundrts.mapfile import Map
            from soundrts.world import World
            from soundrts.worldclient import DirectClient, DummyClient
            from soundrts.worldplayercomputer import Computer

            world = World([], args.seed)
            world.load_and_build_map(Map(str(OLD_MAP)))
            human = DirectClient("idle_human", None)
            human.faction = rules.factions[0]
            human.alliance = "1"
            human.interface = _StubInterface()
            ai = DummyClient("aggressive")
            ai.faction = rules.factions[0]
            ai.alliance = "2"
            world.populate_map([human, ai], random_starts=False)
            hp = next(pl for pl in world.players if not isinstance(pl, Computer))
            comp = next(pl for pl in world.players if isinstance(pl, Computer))

            for i in range(200):
                world.update()
                hs = [
                    o
                    for o in comp.perception
                    if getattr(o, "player", None) is hp
                ]
                if hs:
                    print(f"*** t={world.time} AI 看见 {len(hs)} 个 human 单位")
                    for o in hs:
                        print(
                            f"    {o.type_name}#{o.id} x={o.x} y={o.y} "
                            f"place={o.place.id}/{o.place.name} "
                            f"inside={getattr(o, 'is_inside', None)}"
                        )
                    for avp in comp.allied_vision:
                        for avu in avp.units:
                            for o in hs:
                                try:
                                    if comp._is_seeing(o):
                                        print(
                                            f"    观察者 {avu.type_name}#{avu.id} "
                                            f"x={avu.x} y={avu.y} place={avu.place.id} "
                                            f"sight={avu.sight_range}"
                                        )
                                        print(
                                            f"      avu.get_observed_squares()="
                                            f"{sorted(s.id for s in avu.get_observed_squares())}"
                                        )
                                except Exception as e:
                                    print(f"    err {e!r}")
                    print("    human units now:")
                    for u in hp.units:
                        print(
                            f"      {u.type_name}#{u.id} x={u.x} y={u.y} place={u.place.id} "
                            f"orders={[o.keyword for o in (u.orders or [])]}"
                        )
                    print("    comp units now:")
                    for u in comp.units:
                        print(
                            f"      {u.type_name}#{u.id} x={u.x} y={u.y} place={u.place.id} "
                            f"orders={[o.keyword for o in (u.orders or [])]}"
                        )
                    break
                if i % 10 == 0:
                    print(
                        f"t={world.time:>7} human_peasant="
                        f"{[(u.x, u.y) for u in hp.units if u.type_name == 'peasant']} "
                        f"comp_peasant="
                        f"{[(u.x, u.y) for u in comp.units if u.type_name == 'peasant']}"
                    )
    finally:
        sys.argv = saved
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
