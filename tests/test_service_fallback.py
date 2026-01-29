from __future__ import annotations

import pytest

from src.app.service import FileStorage, StorageBackend


class _ErroringBackend(StorageBackend):
    def __init__(self, *, exc: Exception, fallback_items: list[str]):
        self._exc = exc
        self._fallback_items = fallback_items

    def load_items(self) -> list[str]:  # type: ignore[override]
        raise self._exc

    def load_fallback_items(self) -> list[str]:  # type: ignore[override]
        return list(self._fallback_items)


def test_process_items_uses_fallback_when_enabled() -> None:
    backend = _ErroringBackend(
        exc=RuntimeError("boom"),
        fallback_items=["  pear  ", None, "", "# skip", "apple"],
    )
    storage = FileStorage(primary=backend)

    result = storage.process_items(use_fallback_on_error=True)

    # Fallback items should be normalized and sorted.
    assert result == ["apple", "pear"]


def test_process_items_raises_when_fallback_disabled() -> None:
    backend = _ErroringBackend(exc=RuntimeError("boom"), fallback_items=[])
    storage = FileStorage(primary=backend)

    with pytest.raises(RuntimeError):
        storage.process_items(use_fallback_on_error=False)
