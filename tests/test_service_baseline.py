from __future__ import annotations

from typing import List

from src.app.service import FileStorage, StorageBackend


class _InMemoryBackend:
    def __init__(self, items: List[str]):
        self._items = items

    def load_items(self) -> List[str]:  # type: ignore[override]
        return list(self._items)

    def load_fallback_items(self) -> List[str]:  # type: ignore[override]
        # In the baseline tests we never hit this path on purpose.
        return ["fallback-a", "fallback-b"]


def test_process_items_happy_path_sorted_and_filtered() -> None:
    backend = _InMemoryBackend(["  apple  ", "#comment", "banana", "", "  carrot "])
    storage = FileStorage(primary=backend)

    result = storage.process_items()

    # Only non-empty, non-comment items should remain, sorted alphabetically.
    assert result == ["apple", "banana", "carrot"]
