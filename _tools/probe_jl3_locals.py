"""AoE2 jl3: dump locals of _send_workers_toward_resources when a worker is re-tasked."""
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
    from soundrts.worldplayercomputer import Computer
    from soundrts.worldunit.worldcreature import Creature

sys.argv = saved

logging.disable(logging.WARNING)
config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()

MAP = ROOT / "mods" / "aoe2" / "multi" / "jl3.txt"
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 8

world = World([], 42)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * 1000)
world._build_map()


class _StubInterface:
    def queue_srv_event(self, *a, **k):
        pass

    def __getattr__(self, name):
        return lambda *a, **k: None


human = DirectClient("idle_human", None)
human.faction = "britons"
human.alliance = "1"
human.interface = _StubInterface()
clients = [human]
for faction, alliance in [("franks", "2")]:
    c = DummyClient("intermediate")
    c.faction = faction
    c.alliance = alliance
    clients.append(c)
world.populate_map(clients, random_starts=False, equivalents=True)

comp = [
    p for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
][0]

_orig = Creature.take_order
ACTIVE = [False]
LINES = []
WANT = int(sys.argv[2]) if len(sys.argv) > 2 else 1


def take(self, order, *a, **k):
    if ACTIVE[0] and getattr(self, "player", None) is comp and order:
        if str(order[0]) == "stop":
            fr = sys._getframe(1)
            while fr is not None and fr.f_code.co_name != "_send_workers_toward_resources":
                fr = fr.f_back
            if fr is not None:
                L = fr.f_locals
                LINES.append(
                    "t=%d ri=%s cap=%s sent=%s counts=%s all_caps=%s "
                    "cur_idx=%s at_cap=%s reserved=%s res_reserved_food=%s "
                    "keep_lumber=%s saving=%s ageup_food=%s wood=%s replant=%s"
                    % (
                        world.time // 1000,
                        L.get("resource_index"),
                        L.get("cap"),
                        L.get("sent"),
                        dict(L.get("counts") or {}),
                        dict(L.get("all_caps") or {}),
                        L.get("current_idx"),
                        L.get("at_cap"),
                        L.get("reserved"),
                        comp._resource_is_reserved(2),
                        comp._keep_lumberjacks(),
                        comp._saving_food_for_age(),
                        comp._age_up_needs_food(),
                        comp.resources[1],
                        comp._cultivate_missing_wood(),
                    )
                )
    return _orig(self, order, *a, **k)


Creature.take_order = take

last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    ACTIVE[0] = True
    world.update()
    ACTIVE[0] = False
    t = world.time
    if t - last[0] >= 60000:
        last[0] = t
        print(f"=== t={t//1000}s food={comp.resources[2]/1000:.1f}")
        for line in LINES[:6]:
            print("    " + line)
        print(f"    (total {len(LINES)})")
        LINES.clear()
