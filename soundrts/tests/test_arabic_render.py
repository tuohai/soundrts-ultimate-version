"""Arabic text on screen: run order and unchanged rendering of other languages."""
import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame
import pytest

from soundrts.lib.arabic_render import render_text, split_runs


@pytest.fixture(scope="module")
def font():
    pygame.font.init()
    return pygame.font.Font(None, 20)


def test_numbers_and_latin_names_are_separate_runs():
    assert split_runs("قاعة مدينة 1 في b3 , 75%") == [
        ("قاعة مدينة ", True),
        ("1", False),
        (" في ", True),
        ("b3", False),
        (" , ", True),
        ("75%", False),
    ]
    assert split_runs("5 , 8") == [("5", False), (" , ", True), ("8", False)]
    assert split_runs("The Legend of X، ") == [("The Legend of X", False), ("، ", True)]


def test_text_without_arabic_is_rendered_as_before(font):
    args = ("peasant 1, b3", True, (200, 200, 200), (0, 0, 0))
    before = pygame.image.tobytes(font.render(*args), "RGB")
    assert pygame.image.tobytes(render_text(font, *args), "RGB") == before


def test_arabic_does_not_change_the_font_for_later_text(font):
    before = pygame.image.tobytes(font.render("abc", True, (9, 9, 9)), "RGBA")
    surface = render_text(font, "فلاح 1", True, (200, 200, 200))
    assert surface.get_width() > 0 and surface.get_height() > 0
    after = pygame.image.tobytes(font.render("abc", True, (9, 9, 9)), "RGBA")
    assert after == before
