"""On-screen rendering of Arabic text.

``pygame.font`` draws one left-to-right run, so Arabic comes out reversed with
unconnected letters. ``render_text`` splits a line into Arabic and Latin/number
runs, lets SDL_ttf shape each one, and lays them out from right to left. Lines
without Arabic are rendered exactly as before.
"""
import re

import pygame

_ARABIC = "\u0600-\u065f\u066a-\u06ef\u06fa-\u06ff\u0750-\u077f\ufb50-\ufdff\ufe70-\ufefc"
_HAS_ARABIC = re.compile(f"[{_ARABIC}]")
# Left-to-right runs: Latin words (with what stands between them) and numbers.
# Spaces and punctuation next to Arabic keep the right-to-left order of the line.
_LETTER = rf"[^\W\d_{_ARABIC}]"
_LTR_RUN = re.compile(
    rf"{_LETTER}(?:[^{_ARABIC},;]*[^\W{_ARABIC}])?|[+-]?[0-9]+(?:[.:/][0-9]+)*%?"
)


def split_runs(text):
    """Return ``[(run, is_rtl), ...]`` in reading order."""
    runs = []
    pos = 0
    for m in _LTR_RUN.finditer(text):
        if m.start() > pos:
            runs.append((text[pos : m.start()], True))
        runs.append((m.group(), False))
        pos = m.end()
    if pos < len(text):
        runs.append((text[pos:], True))
    return runs


def _render_run(font, run, rtl, args):
    if not rtl:
        return font.render(run, *args)
    font.set_script("Arab")
    font.set_direction(pygame.DIRECTION_RTL)
    try:
        return font.render(run, *args)
    finally:
        font.set_script("Latn")
        font.set_direction(pygame.DIRECTION_LTR)


def render_text(font, text, *args):
    """Same as ``font.render(text, *args)``, with Arabic shown correctly."""
    if not isinstance(text, str) or not _HAS_ARABIC.search(text):
        return font.render(text, *args)
    try:
        surfaces = [_render_run(font, run, rtl, args) for run, rtl in split_runs(text)]
    except (AttributeError, pygame.error):  # SDL_ttf without text shaping
        return font.render(text, *args)
    if len(surfaces) == 1:
        return surfaces[0]
    width = sum(s.get_width() for s in surfaces)
    height = max(s.get_height() for s in surfaces)
    result = pygame.Surface((width, height), pygame.SRCALPHA)
    x = width
    for s in surfaces:
        x -= s.get_width()
        result.blit(s, (x, 0))
    return result
