#!/usr/bin/env python3
"""aoe2 / jl3: 追踪工人死亡原因与死亡前的订单。"""
from __future__ import annotations

import argparse
import logging
import os
import sys
import warnings
from pathlib import Path

_HERE = Path(__file__).resolve().parent
MAP = _HERE / "mods" / "aoe2" / "multi" / "jl3.txt"


def _silence_logs():
    logging.getLogger().setLevel(logging.CRITICAL)
    for name in ("warning", "info", "debug", "error"):
        setattr(logging, name, lambda *a, **k: None)
    try:
        from soundrts.lib import log as _log

        for name in ("warning", "info", "debug", "error"):
            setattr(_log, name, lambda *a, **k: None)
    except Exception:
        pass


class _StubInterface:
    def queue_srv_event(self, *args, **kwargs):
        pass

    def __getattr__(self, name):
        return lambda *a, **k: None


def _fmt(ms):
    s = ms / 1000.0
    return f"{int(s // 60)}m{s % 60:04.1f}s"


def _build(seed, ai_count=3):
    from soundrts.lib.nofloat import PRECISION
    from soundrts.world import World
    from soundrts.worldclient import DirectClient, DummyClient

    world = World(
        [
            ("players", ["no_enemy_player_left"], ["victory"]),
            ("players", ["no_building_left"], ["defeat"]),
            ("computers", ["no_unit_left"], ["defeat"]),
        ],
        seed,
    )
    world._parse_map(MAP.read_text(encoding="utf-8"))
    world.square_width = int(world.square_width * PRECISION)
    world._build_map()
    human = DirectClient("idle_human", None)
    human.faction = "britons"
    human.alliance = "1"
    human.interface = _StubInterface()
    clients = [human]
    factions = ["franks", "chinese", "mongols"]
    for i in range(ai_count):
        c = DummyClient("intermediate")
        c.faction = factions[i % len(factions)]
        c.alliance = str(i + 2)
        clients.append(c)
    world.populate_map(clients, random_starts=False, equivalents=True)
    return world


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--minutes", type=float, default=12.0)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--every", type=float, default=60.0)
    p.add_argument("--faction", default="franks")
    args = p.parse_args(argv)

    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
    os.chdir(_HERE)
    limit = int(args.minutes * 60 * 1000)
    saved = sys.argv[:]
    sys.argv = [sys.argv[0]]
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            _silence_logs()
            from soundrts import config

            config.debug_mode = 0
            config.mods = "aoe2"
            from soundrts.lib.resource import res as _res

            _res.set_mods("aoe2")
            _res.load_rules_and_ai()
            world = _build(args.seed)
            comps = [
                c
                for c in world.players
                if getattr(c.client, "AI_type", None) == "intermediate"
                and c.faction == args.faction
            ]
            ai = comps[0]
            state = {}
            prev_ids = None
            interval = int(args.every * 1000)
            last = -1
            while world.time < limit:
                world.update()
                cur = {u.id: u for u in ai.units}
                if prev_ids is not None:
                    for uid in prev_ids - set(cur):
                        info = state.get(uid)
                        if info is None:
                            continue
                        if not info.get("worker"):
                            continue
                        print(
                            f"  [t={_fmt(world.time)}] WORKER DIED id={uid} "
                            f"type={info.get('type')} "
                            f"hp={info.get('hp')} last_order={info.get('order')} "
                            f"target={info.get('target')} "
                            f"pos={info.get('place')}"
                        )
                for uid, u in cur.items():
                    orders = getattr(u, "orders", None) or ()
                    o = orders[0] if orders else None
                    state[uid] = {
                        "type": getattr(u, "type_name", "?"),
                        "worker": getattr(u, "type_name", "") in (
                            "peasant",
                            "frank_villager",
                            "chinese_villager",
                            "mongol_herdsman",
                        ),
                        "hp": getattr(u, "hp", None),
                        "order": getattr(o, "keyword", None),
                        "target": getattr(getattr(o, "target", None), "type_name", None),
                        "place": getattr(getattr(u, "place", None), "id", None),
                    }
                prev_ids = set(cur)
                if world.time - last >= interval:
                    last = world.time
                    r = getattr(ai, "resources", None) or ()
                    nw = sum(1 for s in state.values() if s["worker"])
                    print(
                        f"=== t={_fmt(world.time)} === f={r[2]/1000:.0f} "
                        f"w={r[1]/1000:.0f} workers={nw} "
                        f"line={ai._line_nb} save={ai._saving_food_for_age()}"
                    )
                    sys.stdout.flush()
    finally:
        sys.argv = saved
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
