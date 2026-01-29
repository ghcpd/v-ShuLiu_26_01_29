from __future__ import annotations

from typing import List
from unittest.mock import MagicMock

import pytest

from src.app.service import FileStorage


class _RaisingBackend:
    def load_items(self) -> List[str]:  # type: ignore[override]
        raise RuntimeError("primary failure")

    def load_fallback_items(self) -> List[str]:  # type: ignore[override]
        return ["  zed ", "#ignore", "alpha", "", "  beta  "]


def test_process_items_uses_fallback_on_error_when_enabled() -> None:
    storage = FileStorage(primary=_RaisingBackend())

    result = storage.process_items(use_fallback_on_error=True)

    assert result == ["alpha", "beta", "zed"]


def test_process_items_raises_when_fallback_disabled() -> None:
    backend = MagicMock()
    backend.load_items.side_effect = RuntimeError("boom")
    backend.load_fallback_items.return_value = ["should-not-be-used"]

    storage = FileStorage(primary=backend)

    with pytest.raises(RuntimeError, match="boom"):
        storage.process_items(use_fallback_on_error=False)

    backend.load_fallback_items.assert_not_called()
