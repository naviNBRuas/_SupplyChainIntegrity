"""Comprehensive unit tests for build-attestation module."""

import pytest

from build_attestation import (
    ArtifactNotFoundError,
    Attestation,
    AttestationMetadata,
    InvalidAttestationError,
    SerializationError,
    create_attestation,
    hash_artifact,
    verify_attestation,
)
from build_attestation.crypto import generate_ed25519_keypair


class TestHashArtifact:
    """Test artifact hashing functionality."""

    def test_hash_artifact_success(self, tmp_path):
        """Test successful artifact hashing."""
        artifact = tmp_path / "test.bin"
        artifact.write_bytes(b"test content")
        
        digest = hash_artifact(artifact)
        
        assert isinstance(digest, str)
        assert len(digest) == 64  # SHA-256 hex length
        assert digest == "6ae8a75555209fd6c44157c0aed8016e763ff435a19cf186f76863140143ff72"

    def test_hash_artifact_nonexistent(self, tmp_path):
        """Test hashing nonexistent artifact raises error."""
        artifact = tmp_path / "nonexistent.bin"
        
        with pytest.raises(ArtifactNotFoundError) as exc_info:
            hash_artifact(artifact)
        
        assert "not found" in str(exc_info.value).lower()

    def test_hash_artifact_large_file(self, tmp_path):
        """Test hashing large file (>8KB chunks)."""
        artifact = tmp_path / "large.bin"
        artifact.write_bytes(b"x" * 1024 * 1024)  # 1MB
        
        digest = hash_artifact(artifact)
        
        assert len(digest) == 64

    def test_hash_artifact_empty_file(self, tmp_path):
        """Test hashing empty file."""
        artifact = tmp_path / "empty.bin"
        artifact.write_bytes(b"")
        
        digest = hash_artifact(artifact)
        
        assert digest == "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"


class TestCreateAttestation:
    """Test attestation creation."""

    def test_create_attestation_success(self, tmp_path):
        """Test successful attestation creation."""
        artifact = tmp_path / "app.tar.gz"
        artifact.write_bytes(b"artifact content")
        
        priv, pub = generate_ed25519_keypair()
        metadata = AttestationMetadata(
            builder_id="ci://test",
            build_type="test",
            materials=["src/"]
        )
        
        attestation = create_attestation(artifact, metadata, priv, key_id="test-key")
        
        assert isinstance(attestation, Attestation)
        assert attestation.subject_digest is not None
        assert attestation.signature is not None
        assert attestation.key_id == "test-key"
        assert attestation.metadata.builder_id == "ci://test"

    def test_create_attestation_nonexistent_artifact(self, tmp_path):
        """Test creating attestation for nonexistent artifact."""
        artifact = tmp_path / "nonexistent.tar.gz"
        priv, _ = generate_ed25519_keypair()
        metadata = AttestationMetadata(
            builder_id="ci://test",
            build_type="test",
            materials=[]
        )
        
        with pytest.raises(ArtifactNotFoundError):
            create_attestation(artifact, metadata, priv)

    def test_create_attestation_invalid_key(self, tmp_path):
        """Test creating attestation with invalid key."""
        artifact = tmp_path / "app.tar.gz"
        artifact.write_bytes(b"content")
        metadata = AttestationMetadata(
            builder_id="ci://test",
            build_type="test",
            materials=[]
        )
        
        with pytest.raises((InvalidAttestationError, ValueError)):
            create_attestation(artifact, metadata, "invalid-key")

    def test_create_attestation_reproducible(self, tmp_path):
        """Test attestation is reproducible for same artifact."""
        artifact = tmp_path / "app.tar.gz"
        artifact.write_bytes(b"deterministic content")
        
        priv, pub = generate_ed25519_keypair()
        metadata = AttestationMetadata(
            builder_id="ci://test",
            build_type="test",
            materials=[]
        )
        
        att1 = create_attestation(artifact, metadata, priv)
        att2 = create_attestation(artifact, metadata, priv)
        
        assert att1.subject_digest == att2.subject_digest
        # Note: signatures will differ (Ed25519 includes randomness)


class TestVerifyAttestation:
    """Test attestation verification."""

    def test_verify_attestation_success(self, tmp_path):
        """Test successful attestation verification."""
        artifact = tmp_path / "app.tar.gz"
        artifact.write_bytes(b"artifact content")
        
        priv, pub = generate_ed25519_keypair()
        metadata = AttestationMetadata(
            builder_id="ci://test",
            build_type="test",
            materials=[]
        )
        
        attestation = create_attestation(artifact, metadata, priv)
        result = verify_attestation(attestation, pub)
        
        assert result is True

    def test_verify_attestation_wrong_key(self, tmp_path):
        """Test verification fails with wrong public key."""
        artifact = tmp_path / "app.tar.gz"
        artifact.write_bytes(b"artifact content")
        
        priv1, _ = generate_ed25519_keypair()
        _, pub2 = generate_ed25519_keypair()
        
        metadata = AttestationMetadata(
            builder_id="ci://test",
            build_type="test",
            materials=[]
        )
        
        attestation = create_attestation(artifact, metadata, priv1)
        result = verify_attestation(attestation, pub2)
        
        assert result is False

    def test_verify_attestation_no_signature(self, tmp_path):
        """Test verification fails for unsigned attestation."""
        metadata = AttestationMetadata(
            builder_id="ci://test",
            build_type="test",
            materials=[]
        )
        attestation = Attestation(
            subject_digest="abcd" * 16,
            metadata=metadata
        )
        
        _, pub = generate_ed25519_keypair()
        
        with pytest.raises(InvalidAttestationError):
            verify_attestation(attestation, pub)

    def test_verify_attestation_tampered_digest(self, tmp_path):
        """Test verification fails if digest is tampered."""
        artifact = tmp_path / "app.tar.gz"
        artifact.write_bytes(b"artifact content")
        
        priv, pub = generate_ed25519_keypair()
        metadata = AttestationMetadata(
            builder_id="ci://test",
            build_type="test",
            materials=[]
        )
        
        attestation = create_attestation(artifact, metadata, priv)
        # Tamper with digest
        attestation.subject_digest = "0" * 64
        
        result = verify_attestation(attestation, pub)
        
        assert result is False


class TestSerialization:
    """Test attestation serialization."""

    def test_save_and_load_attestation(self, tmp_path):
        """Test round-trip serialization."""
        from build_attestation.attestor import load_attestation, save_attestation
        
        artifact = tmp_path / "app.tar.gz"
        artifact.write_bytes(b"content")
        
        priv, pub = generate_ed25519_keypair()
        metadata = AttestationMetadata(
            builder_id="ci://test",
            build_type="test",
            materials=["src/"]
        )
        
        original = create_attestation(artifact, metadata, priv, key_id="test")
        
        # Save
        attest_file = tmp_path / "attestation.json"
        save_attestation(original, attest_file)
        
        assert attest_file.exists()
        
        # Load
        loaded = load_attestation(attest_file)
        
        assert loaded.subject_digest == original.subject_digest
        assert loaded.signature == original.signature
        assert loaded.key_id == original.key_id
        assert loaded.metadata.builder_id == original.metadata.builder_id
        
        # Verify loaded attestation
        assert verify_attestation(loaded, pub)

    def test_load_nonexistent_file(self, tmp_path):
        """Test loading nonexistent file raises error."""
        from build_attestation.attestor import load_attestation
        
        with pytest.raises(FileNotFoundError):
            load_attestation(tmp_path / "nonexistent.json")

    def test_load_invalid_json(self, tmp_path):
        """Test loading invalid JSON raises error."""
        from build_attestation.attestor import load_attestation
        
        invalid_file = tmp_path / "invalid.json"
        invalid_file.write_text("not valid json{")
        
        with pytest.raises(SerializationError):
            load_attestation(invalid_file)


class TestKeypair:
    """Test keypair operations."""

    def test_save_and_load_keypair(self, tmp_path):
        """Test keypair save/load."""
        from build_attestation.attestor import load_pem, save_keypair
        
        priv, pub = generate_ed25519_keypair()
        
        priv_path = tmp_path / "private.pem"
        pub_path = tmp_path / "public.pem"
        
        save_keypair(priv, pub, priv_path, pub_path)
        
        assert priv_path.exists()
        assert pub_path.exists()
        
        # Check secure permissions on private key
        assert priv_path.stat().st_mode & 0o777 == 0o600
        
        # Load and verify
        loaded_priv = load_pem(priv_path)
        loaded_pub = load_pem(pub_path)
        
        assert loaded_priv == priv
        assert loaded_pub == pub

    def test_generate_keypair_different(self):
        """Test keypair generation produces different keys."""
        priv1, pub1 = generate_ed25519_keypair()
        priv2, pub2 = generate_ed25519_keypair()
        
        assert priv1 != priv2
        assert pub1 != pub2


@pytest.fixture
def tmp_path(tmp_path_factory):
    """Provide temporary directory for tests."""
    return tmp_path_factory.mktemp("test_build_attestation")
