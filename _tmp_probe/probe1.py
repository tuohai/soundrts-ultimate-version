import os
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
from soundrts.lib.resource import res
res.load_rules_and_ai()
res.load_style()
from soundrts.definitions import rules
from soundrts.lib.nofloat import PRECISION as P

names = rules.classnames()
for name in ("new_flyingmachine", "flyingmachine", "peasant", "priest", "boat"):
    if name not in names:
        print(name, "NOT A CLASS")
        continue
    cls = rules.unit_class(name)
    if cls is None:
        print(name, "no unit_class")
        continue
    mdg = getattr(cls, "mdg", "MISSING")
    rdg = getattr(cls, "rdg", "MISSING")
    print(f"{name}: mdg={mdg} ({mdg/P if isinstance(mdg,int) else '?'}) rdg={rdg} ({rdg/P if isinstance(rdg,int) else '?'}) "
          f"mdg_range={getattr(cls,'mdg_range',None)} rdg_range={getattr(cls,'rdg_range',None)} "
          f"mro={[c.__name__ for c in cls.__mro__[:6]]}")
    print("   is_a:", rules.get(name, "is_a"))
