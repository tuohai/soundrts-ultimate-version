import sys
sys.path.insert(0, '.')
import warnings
warnings.simplefilter('ignore')
from soundrts import config
from soundrts.definitions import rules, to_int
from soundrts.lib.resource import res
config.mods = 'aoe2'
res.set_mods('aoe2')
res.load_rules_and_ai()
print('to_int("100") =', to_int("100"))
for n in ['farm', 'orchard', 'food_carcass', 'wood']:
    uc = rules.unit_class(n)
    if uc is None:
        print(n, 'no class')
        continue
    print(n, 'vol_max=', getattr(uc, 'resource_volume_max', None),
          'vol_start=', getattr(uc, 'resource_volume_start', None),
          'prod_qty=', getattr(uc, 'production_qty', None),
          'deposit_vol=', getattr(uc, 'deposit_volume', None))
print('peasant cost:', rules.unit_class('peasant').cost)
print('feudal cost:', rules.unit_class('feudal_age').cost)
print('farm prod cost:', rules.unit_class('farm').production_cost)
