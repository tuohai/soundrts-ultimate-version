import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from soundrts import config
from soundrts.definitions import rules
from soundrts.lib.resource import res
from soundrts.world import World
from soundrts.worldclient import DirectClient

config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()
base = Path("mods/aoe2/single/Saladin")
rules.load(res.text("rules", append=True), (base / "rules.txt").read_text(encoding="utf-8"))
for n in range(1, 7):
    world = World([], 42)
    world._parse_map((base / f"{n}.txt").read_text(encoding="utf-8"))
    world.square_width = int(world.square_width * 1000)
    world._build_map()
    clients = []
    for i in range(1, 3):
        client = DirectClient(f"player{i}", None)
        client.faction = "saracens"
        client.alliance = None
        client.interface = type("I", (), {"queue_srv_event": lambda *a, **k: None})()
        clients.append(client)
    world.populate_map(clients, random_starts=False)
    names = [p._name for p in world.players if hasattr(p, "_name")]
    print(n, len(world.players), sum(len(p.units) for p in world.players))
