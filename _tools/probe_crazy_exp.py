"""crazyMod experiment: does making the revealed hidden building persist in
detected_units (so it stays in perception) let the normal attack machinery
kill it?

Flags (env):
  EXP_REVEAL=0|1  persist revealed hidden buildings in detected_units
  EXP_SEND=0|1    fix the _send_units "already ordered" guard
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
    from soundrts.definitions import VIRTUAL_TIME_INTERVAL
    from soundrts.lib.nofloat import PRECISION as P
    from soundrts.lib.resource import res
    from soundrts.world import World
    from soundrts.worldclient import DummyClient
    from soundrts.worldplayercomputer import Computer
sys.argv = saved

FLAG_REVEAL = os.environ.get("EXP_REVEAL", "1") == "1"
FLAG_SEND = os.environ.get("EXP_SEND", "1") == "1"

config.mods = "crazyMod9beta10"
res.set_mods("crazyMod9beta10")
res.load_rules_and_ai()

INVISIBLE = ("couveuse", "pouponniere", "termitiere", "laboratoire_larvaire",
             "fertiliseur_transgenetique")

if FLAG_REVEAL:
    _orig_upm = Computer._update_perception_and_memory

    def _upm(self):
        rev = getattr(self, "_revealed_hidden_buildings", None)
        if rev:
            det = self.detected_units
            for b in list(rev):
                if getattr(b, "place", None) is not None and getattr(b, "hp", 0) > 0:
                    det.add(b)
                else:
                    rev.discard(b)
        _orig_upm(self)

    Computer._update_perception_and_memory = _upm

    _orig_remember = Computer._remember_detected_hidden_buildings

    def _remember(self):
        _orig_remember(self)
        rev = getattr(self, "_revealed_hidden_buildings", None)
        if rev is None:
            rev = set()
            self._revealed_hidden_buildings = rev
        for b in self._detected_enemy_buildings():
            rev.add(b)

    Computer._remember_detected_hidden_buildings = _remember


if FLAG_SEND:
    def _send_units(self, units, place):
        place = self._world_place_for_pathfinding(place)
        if place is None:
            return
        units = [u for u in units if u.place != place]
        to_move = []
        for u in units:
            if (
                u.orders
                and u.orders[-1].keyword == "go"
                and getattr(u.orders[-1].target, "id", None) == place.id
            ):
                continue
            u.cancel_all_orders()
            to_move.append(u)
        if not to_move:
            return
        used_teleportation = False
        for u, a in self._teleportation_users:
            u.take_order(["use", a, place.id])
            if u.orders and not u.orders[0].is_impossible:
                used_teleportation = True
        enemies = (
            u
            for l in (self.perception, self.memory)
            for u in l
            if u.place is place and self.is_an_enemy(u)
        )
        ground_blocked = []
        for u in to_move:
            if (
                getattr(u, "airground_type", None) == "ground"
                and u.speed > 0
                and not self._unit_can_reach(u, place)
            ):
                ground_blocked.append(u)
                continue
            self._send_unit_to_place(u, place, used_teleportation, enemies)
        if ground_blocked:
            if not self._send_ground_units_by_transport(ground_blocked, place):
                for u in ground_blocked:
                    self._send_unit_to_place(u, place, used_teleportation, enemies)

    Computer._send_units = _send_units


MAP = ROOT / "mods" / "crazyMod9beta10" / "multi" / "z5.txt"
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 20
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 42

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

first_detect = None
killed_at = None
next_report = 0
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    inv = [u for u in zerg.units
           if u.is_a_building and u.type_name in INVISIBLE]
    if inv and any(h in robot.detected_units for h in inv) and first_detect is None:
        first_detect = t
    if first_detect is not None and not inv:
        killed_at = t
        break
    if t < next_report:
        continue
    next_report += 60000
    notes = robot._hidden_building_notes_alive()
    info = ""
    if notes:
        b = notes[0]
        perc = b in robot.perception
        known = robot.known_enemies(b.place)
        onsite = sum(
            1 for u in robot.units
            if not getattr(u, "is_a_building", False)
            and getattr(u, "place", None) is b.place
        )
        info = (f" hatch=({b.place.x},{b.place.y}) perc={perc} "
                f"known={[k.type_name for k in known]} onsite={onsite}")
    print(f"t={t/1000:>6.0f} inv={[(u.type_name, u.hp) for u in inv]}{info}")
    sys.stdout.flush()

print(f"RESULT flags reveal={FLAG_REVEAL} send={FLAG_SEND} seed={SEED} "
      f"detect_s={first_detect/1000 if first_detect else None} "
      f"killed_s={killed_at/1000 if killed_at else None} "
      f"left={[(u.type_name, u.hp) for u in zerg.units if u.is_a_building and u.type_name in INVISIBLE]}")
