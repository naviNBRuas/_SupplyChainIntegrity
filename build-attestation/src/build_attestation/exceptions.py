"""Custom exceptions for build-attestation module."""


class BuildAttestationError(Exception):
    """Base exception for build-attestation errors."""
    pass


class ArtifactNotFoundError(BuildAttestationError):
    """Raised when an artifact file cannot be found."""
    pass


class InvalidAttestationError(BuildAttestationError):
    """Raised when attestation is malformed or invalid."""
    pass


class SignatureVerificationError(BuildAttestationError):
    """Raised when signature verification fails."""
    pass


class KeyError(BuildAttestationError):
    """Raised when key operations fail."""
    pass


class SerializationError(BuildAttestationError):
    """Raised when serialization/deserialization fails."""
    pass
