import pytest
from pathlib import Path
from key_management.providers import FileKeyProvider
from key_management.models import KeyHandle

def test_create_key(tmp_path):
    provider = FileKeyProvider(tmp_path)
    handle = provider.create_key("test-key")
    
    assert handle.key_id == "test-key"
    assert (tmp_path / "test-key.key").exists()
    assert (tmp_path / "test-key.pub").exists()
    assert handle.public_key_pem
    assert handle.private_key_pem

def test_get_public_key(tmp_path):
    provider = FileKeyProvider(tmp_path)
    handle = provider.create_key("test-key")
    
    pub_key = provider.get_public_key("test-key")
    assert pub_key == handle.public_key_pem

def test_sign_verify(tmp_path):
    provider = FileKeyProvider(tmp_path)
    handle = provider.create_key("test-key")
    
    payload = b"test message"
    signature = provider.sign("test-key", payload)
    
    assert isinstance(signature, bytes)
    assert len(signature) > 0
    
    # Verify using cryptography directly to ensure correctness
    from cryptography.hazmat.primitives.asymmetric import ed25519
    from cryptography.hazmat.primitives import serialization
    
    pub_key = serialization.load_pem_public_key(handle.public_key_pem.encode())
    pub_key.verify(signature, payload)

def test_create_key_auto_id(tmp_path):
    provider = FileKeyProvider(tmp_path)
    handle = provider.create_key()
    assert handle.key_id
    assert (tmp_path / f"{handle.key_id}.key").exists()

def test_get_missing_key(tmp_path):
    from key_management.exceptions import KeyNotFoundError
    provider = FileKeyProvider(tmp_path)
    with pytest.raises(KeyNotFoundError):
        provider.get_public_key("missing-key")

def test_sign_missing_key(tmp_path):
    from key_management.exceptions import KeyNotFoundError
    provider = FileKeyProvider(tmp_path)
    with pytest.raises(KeyNotFoundError):
        provider.sign("missing-key", b"payload")
