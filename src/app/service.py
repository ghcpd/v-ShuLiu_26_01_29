from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional, Protocol


class StorageBackend(Protocol):
    def load_items(self) -> List[str]:
        ...

    def load_fallback_items(self) -> List[str]:
        ...


@dataclass
class FileStorage:
    """Very small, slightly messy storage implementation used as a demo.

    In the baseline implementation this class is intentionally a bit clumsy
    (repeated checks, inlined logic). It is a good candidate for refactoring
    without changing behaviour.
    """

    primary: StorageBackend

    def process_items(self, *, use_fallback_on_error: bool = True) -> List[str]:
        """Load items from the primary backend and apply simple processing.

        If ``use_fallback_on_error`` is True and the primary backend raises
        an exception, a fallback path is used instead.
        """

        items = self._load_items_with_optional_fallback(use_fallback_on_error)
        return self._normalize_and_sort(items)

    def _load_items_with_optional_fallback(self, use_fallback_on_error: bool) -> Optional[List[str]]:
        try:
            return self.primary.load_items()
        except Exception:
            if not use_fallback_on_error:
                raise
            # Fallback path – currently untested in the baseline.
            return self.primary.load_fallback_items()

    @staticmethod
    def _normalize_and_sort(items: Optional[List[str]]) -> List[str]:
        normalized: List[str] = []
        for raw in items or []:
            if raw is None:
                continue
            value = str(raw).strip()
            if not value:
                continue
            # Duplicate rule: avoid values that start with "#" (comments)
            if value.startswith("#"):
                continue
            normalized.append(value)

        # Business rule: ensure the result is always sorted for stability
        return sorted(normalized)
