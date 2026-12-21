# -*- coding: utf-8 -*-
"""Debug: how does style resolve ``wonder`` and what does npc_wonder need?"""
from __future__ import annotations

import logging
import os
import sys
import warnings

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

saved = sys.argv
sys.argv = [saved[0] if saved else "probe"]
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    import pygame

    pygame.init()
    pygame.display.set_mode((64, 64))
    from soundrts import config
    from soundrts.definitions import rules, style
    from soundrts.lib.resource import res

sys.argv = saved

config.mods = "aoe2"
res.set_mods("aoe2")
res.load_style()
logging.disable(logging.WARNING)

for name in ("wonder", "keep", "monastery", "building", "aoe_castle", "donjon"):
    d = style._dict.get(name)
    print("%-12s is_a=%-14s title=%-8s class=%s" % (
        name,
        (d or {}).get("is_a"),
        (d or {}).get("title"),
        (d or {}).get("class"),
    ))

print()
print("style.get('wonder','is_a'):", style.get("wonder", "is_a", warn_if_not_found=False))
print("style.get('monastery','is_a'):", style.get("monastery", "is_a", warn_if_not_found=False))
print("style.get('keep','is_a'):", style.get("keep", "is_a", warn_if_not_found=False))

# what does the base res style have?
print()
print("--- style._dict keys containing 'wonder':")
for k in style._dict:
    if "wonder" in k:
        print("   ", k, style._dict[k])
