"""Custom exceptions for cas-store module."""


class CASStoreError(Exception):
    """Base exception for CAS store errors."""
    pass


class DigestNotFoundError(CASStoreError):
    """Raised when digest not found in store."""
    pass


class StorageError(CASStoreError):
    """Raised when storage operations fail."""
    pass


class InvalidDigestError(CASStoreError):
    """Raised when digest format is invalid."""
    pass


class MetadataError(CASStoreError):
    """Raised when metadata operations fail."""
    pass
