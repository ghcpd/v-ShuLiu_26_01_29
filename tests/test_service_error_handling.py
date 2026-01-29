from __future__ import annotations

from typing import List
from unittest.mock import Mock

import pytest

from src.app.service import FileStorage, StorageBackend, _is_valid_item, _normalize_items


class _FailingBackend:
    """Backend that always raises an error on load_items."""

    def load_items(self) -> List[str]:
        raise RuntimeError("Simulated load failure")

    def load_fallback_items(self) -> List[str]:
        return ["fallback-1", "fallback-2", "  fallback-3  ", "#comment"]


def test_process_items_uses_fallback_on_error() -> None:
    """Test that fallback items are used when primary backend fails."""
    backend = _FailingBackend()
    storage = FileStorage(primary=backend)

    result = storage.process_items(use_fallback_on_error=True)

    # Fallback items should be processed normally (sorted, stripped, no comments)
    assert result == ["fallback-1", "fallback-2", "fallback-3"]


def test_process_items_raises_when_fallback_disabled() -> None:
    """Test that exception propagates when fallback is disabled."""
    backend = _FailingBackend()
    storage = FileStorage(primary=backend)

    with pytest.raises(RuntimeError, match="Simulated load failure"):
        storage.process_items(use_fallback_on_error=False)


def test_process_items_with_none_values() -> None:
    """Test that None values are filtered out correctly."""
    backend = Mock(spec=StorageBackend)
    backend.load_items.return_value = [None, "valid", None, "  other  ", None]
    storage = FileStorage(primary=backend)

    result = storage.process_items()

    assert result == ["other", "valid"]


def test_process_items_with_empty_strings() -> None:
    """Test that empty and whitespace-only strings are filtered out."""
    backend = Mock(spec=StorageBackend)
    backend.load_items.return_value = ["item1", "", "   ", "\t\n", "item2"]
    storage = FileStorage(primary=backend)

    result = storage.process_items()

    assert result == ["item1", "item2"]


def test_process_items_with_comment_lines() -> None:
    """Test that lines starting with # are treated as comments and filtered."""
    backend = Mock(spec=StorageBackend)
    backend.load_items.return_value = [
        "valid-item",
        "# This is a comment",
        "#another comment",
        "  #  indented comment",
        "not-a-comment",
    ]
    storage = FileStorage(primary=backend)

    result = storage.process_items()

    assert result == ["not-a-comment", "valid-item"]


def test_process_items_empty_list() -> None:
    """Test that empty input returns empty output."""
    backend = Mock(spec=StorageBackend)
    backend.load_items.return_value = []
    storage = FileStorage(primary=backend)

    result = storage.process_items()

    assert result == []


def test_process_items_none_returned() -> None:
    """Test that None return value is handled gracefully."""
    backend = Mock(spec=StorageBackend)
    backend.load_items.return_value = None
    storage = FileStorage(primary=backend)

    result = storage.process_items()

    assert result == []


def test_is_valid_item_with_valid_strings() -> None:
    """Test _is_valid_item helper with valid inputs."""
    assert _is_valid_item("valid") is True
    assert _is_valid_item("also-valid") is True
    assert _is_valid_item("123") is True


def test_is_valid_item_with_invalid_strings() -> None:
    """Test _is_valid_item helper with invalid inputs."""
    assert _is_valid_item("") is False
    assert _is_valid_item("#comment") is False
    assert _is_valid_item("# another comment") is False


def test_normalize_items_comprehensive() -> None:
    """Test _normalize_items helper with various inputs."""
    raw = ["  apple  ", None, "  zebra", "#comment", "", "banana  ", None]
    
    result = _normalize_items(raw)
    
    # Should be sorted, stripped, no None, no empty, no comments
    assert result == ["apple", "banana", "zebra"]


def test_normalize_items_with_none_input() -> None:
    """Test _normalize_items handles None input gracefully."""
    result = _normalize_items(None)
    
    assert result == []


def test_fallback_items_are_also_normalized() -> None:
    """Test that fallback items go through the same normalization process."""
    backend = Mock(spec=StorageBackend)
    backend.load_items.side_effect = RuntimeError("Failed")
    backend.load_fallback_items.return_value = [
        "  zoo  ",
        "#skip",
        "apple",
        "",
        None,
        "  banana  ",
    ]
    storage = FileStorage(primary=backend)

    result = storage.process_items(use_fallback_on_error=True)

    # Fallback items should be normalized and sorted just like primary items
    assert result == ["apple", "banana", "zoo"]
