"""Build Attestation module for cryptographic build provenance."""
from .attestor import create_attestation, hash_artifact, verify_attestation
from .exceptions import (
    ArtifactNotFoundError,
    BuildAttestationError,
    InvalidAttestationError,
    KeyError,
    SerializationError,
    SignatureVerificationError,
)
from .models import Attestation, AttestationMetadata

__all__ = [
    "Attestation",
    "AttestationMetadata",
    "create_attestation",
    "verify_attestation",
    "hash_artifact",
    "BuildAttestationError",
    "ArtifactNotFoundError",
    "InvalidAttestationError",
    "SignatureVerificationError",
    "KeyError",
    "SerializationError",
]
