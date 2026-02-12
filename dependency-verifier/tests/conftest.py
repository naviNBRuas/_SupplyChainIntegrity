import pytest
from cryptography.hazmat.primitives.asymmetric import ed25519
from cryptography.hazmat.primitives import serialization

@pytest.fixture
def private_key():
    return ed25519.Ed25519PrivateKey.generate()

@pytest.fixture
def public_key_pem(private_key):
    public_key = private_key.public_key()
    return public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo
    ).decode('utf-8')

@pytest.fixture
def signer(private_key):
    def sign(data: bytes) -> bytes:
        return private_key.sign(data)
    return sign
