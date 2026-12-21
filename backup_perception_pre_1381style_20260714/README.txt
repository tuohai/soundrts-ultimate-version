Backup created: backup_perception_pre_1381style_20260714/
Contents: perception.py, base.py, test_partial_sight_and_npc_vision.py, targeting.py
Purpose: restore current improved perception (strict-first + partial 150 quota + Euclidean partial + script NPC fog isolation) if 1.3.8.1-style full Euclidean enemy scan is unsatisfactory.
Restore example:
  copy backup_perception_pre_1381style_20260714\perception.py soundrts\worldplayerbase\perception.py
  copy backup_perception_pre_1381style_20260714\base.py soundrts\worldplayerbase\base.py
  copy backup_perception_pre_1381style_20260714\test_partial_sight_and_npc_vision.py soundrts\tests\test_partial_sight_and_npc_vision.py
