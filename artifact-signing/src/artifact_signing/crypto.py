from __future__ import annotations

import base64
from typing import Tuple

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ed25519
from cryptography.hazmat.primitives.serialization import Encoding, PrivateFormat, PublicFormat, NoEncryption


def generate_ed25519_keypair() -> Tuple[str, str]:
    private_key = ed25519.Ed25519PrivateKey.generate()
    public_key = private_key.public_key()

    private_pem = private_key.private_bytes(
        encoding=Encoding.PEM,
        format=PrivateFormat.PKCS8,
        encryption_algorithm=NoEncryption(),
    ).decode()

    public_pem = public_key.public_bytes(
        encoding=Encoding.PEM,
        format=PublicFormat.SubjectPublicKeyInfo,
    ).decode()

    return private_pem, public_pem


def sign_detached(payload: bytes, private_key_pem: str) -> str:
    private_key = serialization.load_pem_private_key(private_key_pem.encode(), password=None)
    if not isinstance(private_key, ed25519.Ed25519PrivateKey):
        raise ValueError("Only ed25519 private keys are supported")
    signature = private_key.sign(payload)
    return base64.b64encode(signature).decode()


def verify_detached(payload: bytes, signature_b64: str, public_key_pem: str) -> bool:
    try:
        public_key = serialization.load_pem_public_key(public_key_pem.encode())
        if not isinstance(public_key, ed25519.Ed25519PublicKey):
            raise ValueError("Only ed25519 public keys are supported")
        
        signature = base64.b64decode(signature_b64.encode())
        public_key.verify(signature, payload)
        return True
    except (ValueError, InvalidSignature):
        return False
    except Exception:
        # Unexpected errors (e.g. malformed PEM) should probably also return False or propagate?
        # For verification, "False" is usually the safest bet, but logging would be nice.
        # Given this is a library function, raising might be better for non-verification errors 
        # (like "file not found" or "invalid key format"), but the current contract seems to be "return bool".
        # I'll stick to returning False for now to match previous behavior but narrow the scope slightly.
        return False
