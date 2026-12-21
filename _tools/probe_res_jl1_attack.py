"""res jl1: attack timeline — when does the AI build its army and attack?"""
from __future__ import annotations

import logging
import os
import sys
import warnings
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

saved = sys.argv
sys.argv = [saved[0] if saved else "probe"]
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    from soundrts import config
    from soundrts.definitions import VIRTUAL_TIME_INTERVAL
    from soundrts.lib.resource import res
    from soundrts.world import World
    from soundrts.worldclient import DirectClient, DummyClient
    from soundrts.worldunit import Soldier
sys.argv = saved

logging.disable(logging.WARNING)
config.mods = ""
res.set_mods("")
res.load_rules_and_ai()

JL1 = ROOT / "res" / "multi" / "jl1.txt"


def build(seed):
    from soundrts.definitions import rules
    from soundrts.lib.nofloat import PRECISION as P

    faction = rules.factions[0] if rules.factions else "human_faction"
    world = World([], seed)
    world._parse_map(JL1.read_text(encoding="utf-8"))
    world.square_width = int(world.square_width * P)
    world._build_map()

    class _Stub:
        def queue_srv_event(self, *a, **k):
            pass

        def __getattr__(self, n):
            return lambda *a, **k: None

    human = DirectClient("idle_human", None)
    human.faction = faction
    human.alliance = "1"
    human.interface = _Stub()
    cpu = DummyClient("intermediate")
    cpu.faction = faction
    cpu.alliance = "2"
    world.populate_map([human, cpu], random_starts=False)
    players = list(world.players)
    return world, players[0], players[1]


for seed in (42, 45, 47):
    world, hp, comp = build(seed)
    human_start = next(
        (u.place for u in hp.units if getattr(u, "is_a_building", False)), None
    )
    print(f"=== seed {seed} ===")
    disc = None
    enter = None
    first_attack_order = None
    last = -1
    for _ in range(int((14 * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
        world.update()
        t = world.time
        if disc is None:
            for o in comp.perception:
                if getattr(o, "player", None) is hp:
                    disc = t
        if enter is None and human_start is not None:
            for u in list(comp.units):
                tn = getattr(u, "type_name", "")
                if (
                    not getattr(u, "is_a_building", False)
                    and tn not in ("peasant", "worker")
                    and u.place is human_start
                ):
                    enter = t
                    break
        if first_attack_order is None:
            for u in comp.units:
                for o in getattr(u, "orders", None) or ():
                    if getattr(o, "keyword", "") in ("attack", "attack_move", "chase"):
                        first_attack_order = t
                        break
        if t // 30000 != last:
            last = t // 30000
            army = {}
            for u in comp.units:
                if isinstance(u, Soldier):
                    army[getattr(u, "type_name", "?")] = (
                        army.get(getattr(u, "type_name", "?"), 0) + 1
                    )
            blds = [
                getattr(u, "type_name", "?")
                for u in comp.units
                if getattr(u, "is_a_building", False)
            ]
            print(
                f"  t={t:>7} line={getattr(comp, '_line_nb', '?'):>2} "
                f"res={[int(x) for x in comp.resources]} "
                f"upg={list(getattr(comp, 'upgrades', ()))} "
                f"army={army} bld={blds}"
            )
        if enter is not None:
            break
    print(f"  discovery={disc} first_attack_order={first_attack_order} enter={enter}")
