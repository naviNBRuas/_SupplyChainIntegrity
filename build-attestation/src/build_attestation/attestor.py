from __future__ import annotations

import hashlib
import logging
from pathlib import Path
from typing import Optional

from .crypto import sign_detached, verify_detached
from .exceptions import (
    ArtifactNotFoundError,
    InvalidAttestationError,
    KeyError as AttestationKeyError,
    SerializationError,
    SignatureVerificationError,
)
from .models import Attestation, AttestationMetadata

logger = logging.getLogger(__name__)


def hash_artifact(path: Path) -> str:
    """
    Hash artifact file using SHA-256.
    
    Args:
        path: Path to artifact file
        
    Returns:
        Hex-encoded SHA-256 digest
        
    Raises:
        ArtifactNotFoundError: If artifact file doesn't exist
        IOError: If file cannot be read
    """
    if not path.exists():
        raise ArtifactNotFoundError(f"Artifact not found: {path}")
    
    try:
        h = hashlib.sha256()
        with path.open("rb") as f:
            for chunk in iter(lambda: f.read(8192), b""):
                h.update(chunk)
        digest = h.hexdigest()
        logger.debug(f"Hashed artifact {path.name}: {digest[:16]}...")
        return digest
    except IOError as e:
        logger.error(f"Failed to read artifact {path}: {e}")
        raise


def create_attestation(
    artifact_path: Path,
    metadata: AttestationMetadata,
    private_key_pem: str,
    key_id: Optional[str] = None,
) -> Attestation:
    """
    Create cryptographically signed build attestation.
    
    Args:
        artifact_path: Path to artifact to attest
        metadata: Build metadata (builder_id, build_type, etc.)
        private_key_pem: Ed25519 private key in PEM format
        key_id: Optional key identifier
        
    Returns:
        Signed attestation
        
    Raises:
        ArtifactNotFoundError: If artifact doesn't exist
        AttestationKeyError: If signing fails
        InvalidAttestationError: If attestation creation fails
    """
    if not artifact_path.is_file():
        raise ArtifactNotFoundError(f"Artifact not found: {artifact_path}")

    try:
        digest = hash_artifact(artifact_path)
        attestation = Attestation(subject_digest=digest, metadata=metadata, key_id=key_id)
        payload = attestation.canonical_payload()
        signature = sign_detached(payload, private_key_pem)
        attestation.signature = signature
        logger.info(f"Created attestation for {artifact_path.name} (digest: {digest[:16]}...)")
        return attestation
    except Exception as e:
        logger.error(f"Failed to create attestation: {e}")
        raise InvalidAttestationError(f"Attestation creation failed: {e}") from e


def verify_attestation(attestation: Attestation, public_key_pem: str) -> bool:
    """
    Verify attestation signature.
    
    Args:
        attestation: Attestation to verify
        public_key_pem: Ed25519 public key in PEM format
        
    Returns:
        True if signature is valid
        
    Raises:
        InvalidAttestationError: If attestation is malformed
        SignatureVerificationError: If verification fails
    """
    if attestation.signature is None:
        raise InvalidAttestationError("Attestation has no signature")
    
    try:
        payload = attestation.canonical_payload()
        result = verify_detached(payload, attestation.signature, public_key_pem)
        if result:
            logger.info(f"Attestation signature verified (digest: {attestation.subject_digest[:16]}...)")
        else:
            logger.warning(f"Attestation signature verification failed (digest: {attestation.subject_digest[:16]}...)")
        return result
    except Exception as e:
        logger.error(f"Verification error: {e}")
        raise SignatureVerificationError(f"Verification failed: {e}") from e


def save_attestation(attestation: Attestation, path: Path) -> None:
    """
    Save attestation to JSON file.
    
    Args:
        path: Output file path
        attestation: Attestation to save
        
    Raises:
        SerializationError: If saving fails
    """
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(attestation.to_signed_json())
        logger.debug(f"Saved attestation to {path}")
    except Exception as e:
        logger.error(f"Failed to save attestation: {e}")
        raise SerializationError(f"Failed to save attestation: {e}") from e


def load_attestation(path: Path) -> Attestation:
    """
    Load attestation from JSON file.
    
    Args:
        path: Path to attestation file
        
    Returns:
        Loaded attestation
        
    Raises:
        FileNotFoundError: If file doesn't exist
        SerializationError: If parsing fails
    """
    if not path.exists():
        raise FileNotFoundError(f"Attestation file not found: {path}")
    
    try:
        raw = path.read_text()
        attestation = Attestation.from_json(raw)
        logger.debug(f"Loaded attestation from {path}")
        return attestation
    except Exception as e:
        logger.error(f"Failed to load attestation: {e}")
        raise SerializationError(f"Failed to parse attestation: {e}") from e


def save_keypair(private_pem: str, public_pem: str, private_path: Path, public_path: Path) -> None:
    """
    Save Ed25519 keypair to PEM files.
    
    Args:
        private_pem: Private key PEM content
        public_pem: Public key PEM content
        private_path: Output path for private key
        public_path: Output path for public key
        
    Raises:
        AttestationKeyError: If saving fails
    """
    try:
        private_path.parent.mkdir(parents=True, exist_ok=True)
        public_path.parent.mkdir(parents=True, exist_ok=True)
        
        private_path.write_text(private_pem)
        private_path.chmod(0o600)  # Secure permissions
        public_path.write_text(public_pem)
        
        logger.info(f"Saved keypair: private={private_path}, public={public_path}")
    except Exception as e:
        logger.error(f"Failed to save keypair: {e}")
        raise AttestationKeyError(f"Failed to save keypair: {e}") from e


def load_pem(path: Path) -> str:
    """
    Load PEM-encoded key from file.
    
    Args:
        path: Path to PEM file
        
    Returns:
        PEM content as string
        
    Raises:
        FileNotFoundError: If file doesn't exist
        AttestationKeyError: If loading fails
    """
    if not path.exists():
        raise FileNotFoundError(f"PEM file not found: {path}")
    
    try:
        pem = path.read_text()
        logger.debug(f"Loaded PEM from {path}")
        return pem
    except Exception as e:
        logger.error(f"Failed to load PEM: {e}")
        raise AttestationKeyError(f"Failed to load PEM: {e}") from e
