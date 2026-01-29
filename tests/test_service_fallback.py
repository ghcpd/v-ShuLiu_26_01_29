from __future__ import annotations

import pytest

from src.app.service import FileStorage, StorageBackend


class _FailingBackend:
    def __init__(self, fallback_items):
        self._fallback_items = fallback_items

    def load_items(self):  # type: ignore[override]
        raise RuntimeError("primary load failed")

    def load_fallback_items(self):  # type: ignore[override]
        return self._fallback_items


def test_process_items_fallback_path_normalizes_and_sorts():
    backend = _FailingBackend(["  zulu  ", None, "#comment", "alpha", "", "  bravo "])
    storage = FileStorage(primary=backend)

    result = storage.process_items(use_fallback_on_error=True)

    assert result == ["alpha", "bravo", "zulu"]


def test_process_items_raises_when_fallback_disabled():
    backend = _FailingBackend(["fallback-a"])
    storage = FileStorage(primary=backend)

    with pytest.raises(RuntimeError):
        storage.process_items(use_fallback_on_error=False)
