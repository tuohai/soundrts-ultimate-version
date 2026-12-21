"""crazyMod: trace the ROBOT AI's hidden-enemy hunt behaviour.

Every 30s prints the AI's own state: hidden-building notes, suspect
squares, whether the sweep is active, each detector (type, position,
assigned target, current orders) and the army/tower counts.

Used to compare the reachable-aware sweep assignment against the old
"first free target" behaviour.
"""
from __future__ import annotations

import os
import sys
import warnings
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

saved = sys.argv
sys.argv = [saved[0] if saved else "probe"]
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    from soundrts import config
    from soundrts.definitions import VIRTUAL_TIME_INTERVAL, rules
    from soundrts.lib.nofloat import PRECISION as P
    from soundrts.lib.resource import res
    from soundrts.world import World
    from soundrts.worldclient import DummyClient
    from soundrts.worldplayercomputer import Computer
    sys.argv = saved

config.mods = "crazyMod9beta10"
res.set_mods("crazyMod9beta10")
res.load_rules_and_ai()

MAP = ROOT / "mods" / "crazyMod9beta10" / "multi" / "z5.txt"
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 15
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 5

if os.environ.get("PROBE_NO_REACHABLE_ASSIGN"):
    def _old_assign(self, detector, targets):
        assignments = getattr(self, "_sweep_assignments", None)
        if assignments is None:
            assignments = {}
            self._sweep_assignments = assignments
        key = id(detector)
        current = assignments.get(key)
        if current is not None:
            for t in targets:
                if t is current:
                    return current
        if not targets:
            return None
        taken = {
            id(place)
            for other_key, place in assignments.items()
            if other_key != key
        }
        for candidate in targets:
            if id(candidate) not in taken:
                assignments[key] = candidate
                return candidate
        target = targets[0]
        assignments[key] = target
        return target

    Computer._sweep_assignment_for = _old_assign
    print("PROBE: reachable-assignment DISABLED")


if os.environ.get("PROBE_TRACE_ATTACK"):
    _orig_ev = Computer._eventually_attack

    def _traced_ev(self, places):
        names = [getattr(p, "name", "?") for p in places]
        try:
            men = {getattr(p, "name", "?"): self.enemy_menace(p) for p in places}
        except Exception as e:
            men = f"err {e}"
        try:
            units = list(self._idle_fighters)
            force = sum(
                int(getattr(u, "menace", 0) or 0)
                for u in units
                if getattr(u, "speed", 0) > 0
            )
        except Exception:
            force = "?"
        print(f"    [EV] {getattr(self, 'faction', '?')} "
              f"eventually_attack({names}) menace={men} force={force}")
        return _orig_ev(self, places)

    Computer._eventually_attack = _traced_ev

    _orig_su = Computer._hidden_enemy_strike_units

    def _traced_su(self):
        units = _orig_su(self)
        ready = self._hidden_enemy_strike_planes_ready(
            units, self._hidden_enemy_attack_targets()
        )
        print(f"    [SU] {getattr(self, 'faction', '?')} "
              f"strike_units={[getattr(u, 'type_name', '?') for u in units]} "
              f"ready_planes={sorted(ready)}")
        return units

    Computer._hidden_enemy_strike_units = _traced_su

from soundrts.worldunit import Soldier

world = World([], SEED)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * P)
world._build_map()
clients = []
for i, fac in enumerate(["vermine", "robotique"], start=1):
    c = DummyClient("intermediate")
    c.faction = fac
    c.alliance = str(i)
    clients.append(c)
world.populate_map(clients, random_starts=False, equivalents=True)
comps = [
    p for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]
robot = next(c for c in comps if c.faction == "robotique")
zerg = next(c for c in comps if c.faction == "vermine")

INVISIBLE = ("couveuse", "pouponniere", "termitiere", "laboratoire_larvaire",
             "fertiliseur_transgenetique")

next_report = 0
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    if world.time < next_report:
        continue
    next_report += 30000
    arm = [u for u in robot.units if isinstance(u, Soldier) and not u.is_a_building]
    towers = [u for u in robot.units
              if getattr(u, "type_name", "") == "tour_laser"]
    notes = robot._hidden_building_notes_alive()
    sus = robot._hidden_base_suspect_places()
    print(f"t={world.time/1000:>6.0f}s army={len(arm)} towers={len(towers)} "
          f"gold={getattr(robot, 'gold', '?')} "
          f"sweep={getattr(robot, '_hidden_enemy_sweep_active', None)} "
          f"notes={[(n.type_name, getattr(n.place, 'name', None)) for n in notes]} "
          f"sus={[getattr(s, 'name', None) for s in sus]}")
    for u in robot._sweep_detector_units():
        assign = getattr(robot, "_sweep_assignments", {}) or {}
        tgt = assign.get(id(u))
        orders = [o.keyword for o in (u.orders or [])]
        print(f"      det {u.type_name}@{getattr(getattr(u, 'place', None), 'name', None)}"
              f" -> {getattr(tgt, 'name', None)} orders={orders} hp={u.hp}")
    zarm = [u for u in zerg.units if isinstance(u, Soldier) and not u.is_a_building]
    zinv = [(u.type_name, u.hp, getattr(u.place, "name", None))
            for u in zerg.units
            if u.is_a_building and u.type_name in INVISIBLE]
    print(f"      ZERG army={len(zarm)} inv={zinv}")
    # Where is the robot army, and what is it fighting?
    locs = {}
    for u in arm:
        locs.setdefault(getattr(getattr(u, "place", None), "name", "?"), []).append(u)
    for place, us in sorted(locs.items(), key=lambda kv: str(kv[0])):
        tgt = {}
        for u in us:
            o = (u.orders or [None])[0]
            k = getattr(o, "keyword", None)
            tgt[k] = tgt.get(k, 0) + 1
        print(f"      RARM {place}: {len(us)} orders={tgt}")
    # Neutral / other players' armies
    for p in world.players:
        if p in (robot, zerg):
            continue
        pu = [u for u in p.units if isinstance(u, Soldier) and not u.is_a_building]
        if pu:
            nl = {}
            for u in pu:
                nl[getattr(getattr(u, "place", None), "name", "?")] = \
                    nl.get(getattr(getattr(u, "place", None), "name", "?"), 0) + 1
            print(f"      OTHER({getattr(p, 'faction', '?')}) army={len(pu)} {nl}")
