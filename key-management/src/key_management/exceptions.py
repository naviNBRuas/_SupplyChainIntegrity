"""Custom exceptions for key-management module."""


class KeyManagementError(Exception):
    """Base exception for key-management errors."""
    pass


class KeyNotFoundError(KeyManagementError):
    """Raised when key cannot be found."""
    pass


class KeyGenerationError(KeyManagementError):
    """Raised when key generation fails."""
    pass


class KeyRotationError(KeyManagementError):
    """Raised when key rotation fails."""
    pass


class UnsupportedAlgorithmError(KeyManagementError):
    """Raised when algorithm is not supported."""
    pass


class ProviderError(KeyManagementError):
    """Raised when key provider operations fail."""
    pass
