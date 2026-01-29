from __future__ import annotations

import pytest

from src.app.service import FileStorage


class _ErrorBackend:
    def __init__(self, fallback_items: list[str]):
        self.fallback_items = fallback_items

    def load_items(self):  # type: ignore[override]
        raise RuntimeError("boom")

    def load_fallback_items(self):  # type: ignore[override]
        return list(self.fallback_items)


def test_process_items_uses_fallback_when_primary_fails():
    backend = _ErrorBackend([" fallback", "apple"])
    storage = FileStorage(primary=backend)

    result = storage.process_items()

    # Fallback items should be normalized and sorted
    assert result == ["apple", "fallback"]


def test_process_items_raises_when_fallback_disabled():
    backend = _ErrorBackend(["x"])
    storage = FileStorage(primary=backend)

    with pytest.raises(RuntimeError):
        storage.process_items(use_fallback_on_error=False)
