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
        an exception, a fallback path is used instead. The baseline tests only
        cover the normal path; your future tests should also cover the
        fallback/error-handling path.
        """

        items = self._load_items_with_optional_fallback(
            use_fallback_on_error=use_fallback_on_error
        )
        normalized = _normalize_items(items)

        # Business rule: ensure the result is always sorted for stability
        return sorted(normalized)

    def _load_items_with_optional_fallback(
        self, *, use_fallback_on_error: bool
    ) -> Optional[List[str]]:
        """Load items from primary backend, optionally falling back on errors."""
        try:
            return self.primary.load_items()
        except Exception:
            if not use_fallback_on_error:
                raise
            # Fallback path – previously untested in the baseline.
            return self.primary.load_fallback_items()


def _normalize_items(items: Optional[List[str]]) -> List[str]:
    """Normalize and filter raw items into a clean list of strings."""
    if not items:
        return []

    normalized: List[str] = []
    for raw in items:
        value = _normalize_value(raw)
        if value is not None:
            normalized.append(value)
    return normalized


def _normalize_value(raw: object | None) -> Optional[str]:
    """Convert raw value to string, trim, and filter out empties/comments."""
    if raw is None:
        return None

    value = str(raw).strip()
    if not value:
        return None
    if value.startswith("#"):
        return None
    return value
