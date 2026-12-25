# -*- coding: utf-8 -*-
"""Esc back from a sub-item detail must restore horizontal (left/right) focus.

Regression: drilling into train/research/use/upgrade detail with Enter and
pressing Esc used to jump back to the first sub-item. The cause was the
terrain refresh rebuilding the attribute list and unconditionally resetting
``_current_sub_item_index`` to 0 right after the saved index was restored,
plus the single-slot saved state losing the outer level on nested drill-in.
"""
from __future__ import annotations

from types import SimpleNamespace

import pytest

from soundrts.attributes.utils import (
    normalize_nav_item,
    peek_saved_attributes_state,
    pop_saved_attributes_state,
    push_saved_attributes_state,
    restore_sub_item_index,
)


def _parent(sub_items, sub_index, attr_index=3):
    return SimpleNamespace(
        _attributes_screen_unit=object(),
        _attributes_screen_attrs=[("", ["x"], [1])] * 4,
        _current_attribute_index=attr_index,
        _current_sub_item_index=sub_index,
        _current_attribute_sub_items=list(sub_items),
        _saved_attributes_state=None,
        _saved_attributes_stack=[],
        _in_detail_attributes_screen=False,
        _attrs_terrain_type="plain",
    )


def test_restore_sub_item_index_by_identity():
    items = [["a"], ["b"], ["c"]]
    assert restore_sub_item_index(items, 0, ["c"]) == 2
    # Identity missing -> fall back to saved numeric index
    assert restore_sub_item_index(items, 1, None) == 1
    # Index out of range -> 0
    assert restore_sub_item_index(items, 9, None) == 0


def test_push_pop_preserves_sub_item_identity_and_nesting():
    parent = _parent([["a"], ["b"], ["c"]], 2)
    push_saved_attributes_state(parent)
    saved = peek_saved_attributes_state(parent)
    assert saved["sub_index"] == 2
    assert saved["sub_item"] == normalize_nav_item(["c"])

    # Nested drill-in: detail screen selects its own sub-item and pushes again
    parent._current_attribute_index = 1
    parent._current_attribute_sub_items = [["x"], ["y"]]
    parent._current_sub_item_index = 1
    parent._attributes_screen_attrs = [("", ["inner"], [1])]
    push_saved_attributes_state(parent)
    assert len(parent._saved_attributes_stack) == 2

    inner = pop_saved_attributes_state(parent)
    assert inner["sub_item"] == normalize_nav_item(["y"])
    outer = pop_saved_attributes_state(parent)
    assert outer["sub_item"] == normalize_nav_item(["c"])
    assert outer["index"] == 3
    assert parent._saved_attributes_state is None


def _make_keybindings_parent(monkeypatch):
    import soundrts.attributes.key_bindings as kb

    monkeypatch.setattr(kb.voice, "item", lambda *_a, **_k: None)

    parent = _parent([[10], [20], [30], [40]], 2)
    parent._in_attributes_screen = True
    parent.interface = SimpleNamespace()
    parent._original_bindings = object()
    displayed = {}

    def fake_display():
        displayed["sub_index"] = parent._current_sub_item_index
        displayed["index"] = parent._current_attribute_index

    parent.main_display = SimpleNamespace(_display_current_attribute=fake_display)
    push_saved_attributes_state(parent)
    # Simulate detail screen overwriting focus
    parent._in_detail_attributes_screen = True
    parent._current_attribute_index = 0
    parent._current_sub_item_index = 0
    parent._current_attribute_sub_items = []
    bindings = kb.KeyBindings(parent)
    monkeypatch.setattr(bindings, "_setup_attributes_screen_bindings", lambda: None)
    return parent, bindings, displayed


def test_escape_restores_sub_item_focus(monkeypatch):
    parent, bindings, displayed = _make_keybindings_parent(monkeypatch)
    bindings.cmd__exit_attributes_screen()
    assert parent._current_sub_item_index == 2
    assert parent._current_attribute_index == 3
    assert displayed["sub_index"] == 2
    assert parent._in_detail_attributes_screen is False


def test_escape_nested_returns_one_level_keeping_detail_flag(monkeypatch):
    parent, bindings, displayed = _make_keybindings_parent(monkeypatch)
    # Outer level already pushed; push inner detail level
    parent._current_attribute_index = 1
    parent._current_attribute_sub_items = [["x"], ["y"]]
    parent._current_sub_item_index = 1
    parent._attributes_screen_attrs = [("", ["inner"], [1])]
    push_saved_attributes_state(parent)
    parent._in_detail_attributes_screen = True
    parent._current_sub_item_index = 0

    bindings.cmd__exit_attributes_screen()
    # Back to inner detail screen, focus still on "y"
    assert parent._current_sub_item_index == 1
    assert parent._in_detail_attributes_screen is True
    assert peek_saved_attributes_state(parent) is not None

    bindings.cmd__exit_attributes_screen()
    assert parent._current_sub_item_index == 2
    assert parent._current_attribute_index == 3
    assert parent._in_detail_attributes_screen is False


def test_terrain_refresh_keeps_sub_item_focus(monkeypatch):
    from soundrts.attributes.display_interface import DisplayInterface
    import soundrts.attributes.terrain_effective as terrain_mod

    monkeypatch.setattr(terrain_mod, "current_terrain_type", lambda u: "forest")

    items = [["a"], ["b"], ["c"]]
    mi = _parent(items, 2, attr_index=1)
    mi._attributes_screen_attrs = [
        ("", ["hp"], ["10"]),
        ("", ["can_train"], ("CAN_TRAIN_ITEMS", items)),
    ]
    mi._in_attributes_screen = True
    mi._attrs_terrain_type = "plain"  # stale -> refresh triggers
    mi._attributes_screen_unit = SimpleNamespace()

    disp = object.__new__(DisplayInterface)
    disp.main_interface = mi

    def fake_populate(u, attrs):
        # Rebuilt list: same rows, sub-items reordered (c first)
        attrs.append(("", ["hp"], ["10"]))
        attrs.append(("", ["can_train"],
                      ("CAN_TRAIN_ITEMS", [["c"], ["a"], ["b"]])))

    disp.populate_unit_attributes = fake_populate
    assert disp.refresh_attributes_for_terrain_if_needed() is True
    # Focus follows item "c" to its new position 0, not blindly index 2,
    # and certainly not reset just because the list was rebuilt.
    assert mi._current_attribute_index == 1
    assert mi._current_sub_item_index == 0
    assert mi._current_attribute_sub_items == [["c"], ["a"], ["b"]]

    # Same-order rebuild keeps index 2
    mi._current_sub_item_index = 2
    mi._current_attribute_sub_items = [["c"], ["a"], ["b"]]
    mi._attrs_terrain_type = "plain"

    def fake_populate2(u, attrs):
        attrs.append(("", ["hp"], ["10"]))
        attrs.append(("", ["can_train"],
                      ("CAN_TRAIN_ITEMS", [["c"], ["a"], ["b"]])))

    disp.populate_unit_attributes = fake_populate2
    assert disp.refresh_attributes_for_terrain_if_needed() is True
    assert mi._current_sub_item_index == 2
