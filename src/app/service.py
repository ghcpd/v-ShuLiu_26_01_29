from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, List, Optional, Protocol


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

        items = _load_items_with_fallback(
            self.primary,
            use_fallback_on_error=use_fallback_on_error,
        )
        normalized = _normalize_items(items or [])

        # Business rule: ensure the result is always sorted for stability
        return sorted(normalized)


def _load_items_with_fallback(
    backend: StorageBackend,
    *,
    use_fallback_on_error: bool,
) -> Optional[List[str]]:
    try:
        return backend.load_items()
    except Exception:
        if not use_fallback_on_error:
            raise
        # Fallback path – currently untested in the baseline.
        return backend.load_fallback_items()


def _normalize_items(items: Iterable[object]) -> List[str]:
    normalized: List[str] = []
    for raw in items:
        if raw is None:
            continue
        value = str(raw).strip()
        if not value:
            continue
        # Avoid values that start with "#" (comments)
        if value.startswith("#"):
            continue
        normalized.append(value)
    return normalized
