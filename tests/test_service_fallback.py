from __future__ import annotations

from unittest.mock import Mock

import pytest

from src.app.service import FileStorage


def test_process_items_fallback_path_used_on_error() -> None:
    backend = Mock()
    backend.load_items.side_effect = RuntimeError("primary failed")
    backend.load_fallback_items.return_value = ["  beta ", "#ignore", "", None, "alpha"]

    storage = FileStorage(primary=backend)

    result = storage.process_items()

    assert result == ["alpha", "beta"]
    backend.load_fallback_items.assert_called_once_with()


def test_process_items_raises_when_fallback_disabled() -> None:
    backend = Mock()
    backend.load_items.side_effect = ValueError("boom")

    storage = FileStorage(primary=backend)

    with pytest.raises(ValueError):
        storage.process_items(use_fallback_on_error=False)
