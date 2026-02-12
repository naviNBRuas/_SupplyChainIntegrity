"""Custom exceptions for transparency-log module."""


class TransparencyLogError(Exception):
    """Base exception for transparency-log errors."""
    pass


class LogStorageError(TransparencyLogError):
    """Raised when log storage operations fail."""
    pass


class InvalidProofError(TransparencyLogError):
    """Raised when inclusion proof is invalid."""
    pass


class ProofVerificationError(TransparencyLogError):
    """Raised when proof verification fails."""
    pass


class IndexOutOfRangeError(TransparencyLogError):
    """Raised when accessing invalid log entry index."""
    pass


class InvalidPayloadError(TransparencyLogError):
    """Raised when payload cannot be processed."""
    pass
