from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional, Protocol


class StorageBackend(Protocol):
    def load_items(self) -> List[str]:
        ...

    def load_fallback_items(self) -> List[str]:
        ...


def _is_valid_item(value: str) -> bool:
    """Check if an item value is valid (non-empty and not a comment).
    
    Args:
        value: The item value to validate (already stripped).
    
    Returns:
        True if the item should be included in the result.
    """
    if not value:
        return False
    if value.startswith("#"):
        return False
    return True


def _normalize_items(raw_items: Optional[List[str]]) -> List[str]:
    """Normalize a list of raw items by stripping, filtering, and sorting.
    
    Args:
        raw_items: List of raw item strings that may contain None, whitespace, or comments.
    
    Returns:
        Sorted list of valid, normalized items.
    """
    normalized: List[str] = []
    
    for raw in raw_items or []:
        if raw is None:
            continue
        value = str(raw).strip()
        if _is_valid_item(value):
            normalized.append(value)
    
    return sorted(normalized)


@dataclass
class FileStorage:
    """Storage implementation for loading and processing items.

    Refactored for clarity with extracted helper functions for validation
    and normalization. All business logic remains unchanged.
    """

    primary: StorageBackend

    def process_items(self, *, use_fallback_on_error: bool = True) -> List[str]:
        """Load items from the primary backend and apply simple processing.

        If ``use_fallback_on_error`` is True and the primary backend raises
        an exception, a fallback path is used instead.
        
        Args:
            use_fallback_on_error: Whether to use fallback items on error.
        
        Returns:
            Sorted list of normalized, valid items.
        """
        items: Optional[List[str]] = None
        
        try:
            items = self.primary.load_items()
        except Exception:
            if not use_fallback_on_error:
                raise
            # Fallback path when primary backend fails
            items = self.primary.load_fallback_items()

        return _normalize_items(items)
