"""AoE2 jl3: dump the age-up decision state each minute.

Shows why the 500-food feudal click does not happen: the saving phase, the
phase cost, the food on hand, the click attempt and the deferral flags.
"""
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
    from soundrts.definitions import VIRTUAL_TIME_INTERVAL, rules
    from soundrts.lib.resource import res
    from soundrts.world import World
    from soundrts.worldclient import DirectClient, DummyClient
    from soundrts.worldplayercomputer import Computer
sys.argv = saved

logging.disable(logging.WARNING)
config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()

MAPNAME = sys.argv[1] if len(sys.argv) > 1 else "jl3.txt"
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 20
SEED = int(sys.argv[3]) if len(sys.argv) > 3 else 42
MAP = ROOT / "mods" / "aoe2" / "multi" / MAPNAME

world = World([], SEED)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * 1000)
world._build_map()


class _StubInterface:
    def queue_srv_event(self, *args, **kwargs):
        pass

    def __getattr__(self, name):
        return lambda *a, **k: None


human = DirectClient("idle_human", None)
human.faction = "britons"
human.alliance = "1"
human.interface = _StubInterface()
clients = [human]
for faction, alliance in [("franks", "2"), ("britons", "3"), ("franks", "4")]:
    c = DummyClient("intermediate")
    c.faction = faction
    c.alliance = alliance
    clients.append(c)
world.populate_map(clients, random_starts=False, equivalents=True)

comps = [
    p for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]
print(f"map={MAPNAME} seed={SEED} minutes={MINUTES}")

last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 60000:
        continue
    last[0] = t
    for c in comps:
        r = list(getattr(c, "resources", ()) or ())
        food = r[2] // 1000 if len(r) > 2 else 0
        wood = r[1] // 1000 if len(r) > 1 else 0
        ups = set(getattr(c, "upgrades", None) or ())
        saving = c._saving_phase_name()
        unmet = c._plan_unmet_phase_names(lookahead=False)
        unmet_la = c._plan_unmet_phase_names(lookahead=True)
        click = c._should_click_plan_phase()
        inprog = c._age_click_in_progress()
        n_w = len(getattr(c, "_workers", ()) or ())
        hold = c._should_hold_extra_workers(n_w, c._primary_worker_type_name())
        print(f"t={t // 1000:5d} {getattr(c, 'faction', '?'):>8} food={food:4d} wood={wood:4d} "
              f"vils={n_w} line={c._line_nb} "
              f"saving={saving} unmet={unmet} unmetLA={unmet_la} "
              f"click={click} inprog={inprog} hold_vils={hold} "
              f"feudal_done={'feudal_age' in ups}")
