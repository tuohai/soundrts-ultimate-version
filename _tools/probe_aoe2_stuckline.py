"""AoE2 jl3: why is the plan line stuck (get line never completes)?"""
from __future__ import annotations

import logging
import os
import re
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
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 15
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
    p
    for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]

last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 180000:
        continue
    last[0] = t
    print(f"===== t={t // 1000}s =====")
    for c in comps:
        plan = getattr(c, "_plan", None) or ()
        try:
            line = plan[c._line_nb]
        except Exception:
            line = "?"
        saving = c._saving_food_for_age()
        pairs = []
        if isinstance(line, str) and line.startswith("get "):
            for tok in line.split()[1:]:
                if re.match("^[0-9]+$", tok):
                    pairs.append(("N", int(tok)))
                    continue
                pairs.append((tok, c.nb(c.equivalent(tok))))
        print(f"  {getattr(c, 'faction', '?'):>9} line={c._line_nb} {line!r} "
              f"tokens={pairs} res={[round(x / 1000) for x in getattr(c, 'resources', ())][:3]} "
              f"saving={saving} upgrades={sorted(getattr(c, 'upgrades', ()) or ())}")
        for tok, cnt in pairs:
            if tok == "N":
                continue
            w = c.equivalent(tok)
            uc = rules.unit_class(w)
            if uc is None:
                print(f"      {tok}: UNKNOWN")
                continue
            cost = getattr(uc, "cost", None) or ()
            defer = c._defer_plan_get_token(w, saving_for_feudal=saving)
            makers = rules.get_makers(w)
            maker_nbs = {m: c.nb(m) for m in (makers or ())}
            print(f"      {tok}({w}) nb={cnt} cost={cost} defer={defer} "
                  f"makers={maker_nbs} pop={getattr(uc,'population_cost',None)}")
