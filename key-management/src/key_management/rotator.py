from __future__ import annotations

from pathlib import Path

from .providers import FileKeyProvider
from .models import KeyHandle


def rotate_key(provider: FileKeyProvider, old_key_id: str | None = None) -> KeyHandle:
    """Generate a new key; optionally retain old key id for reference."""
    new_handle = provider.create_key()
    if old_key_id:
        # Keep old key files; caller decides retirement policy.
        pass
    return new_handle
