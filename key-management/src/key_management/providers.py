from __future__ import annotations

import base64
import uuid
from pathlib import Path
from typing import Optional

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ed25519

from .models import KeyHandle
from .exceptions import KeyNotFoundError, KeyGenerationError, ProviderError


class KeyProvider:
    def create_key(self, key_id: Optional[str] = None) -> KeyHandle:  # pragma: no cover - interface
        raise NotImplementedError

    def get_public_key(self, key_id: str) -> str:  # pragma: no cover - interface
        raise NotImplementedError

    def sign(self, key_id: str, payload: bytes) -> bytes:  # pragma: no cover - interface
        raise NotImplementedError


class FileKeyProvider(KeyProvider):
    def __init__(self, directory: Path):
        self.directory = directory
        self.directory.mkdir(parents=True, exist_ok=True)

    def _priv_path(self, key_id: str) -> Path:
        return self.directory / f"{key_id}.key"

    def _pub_path(self, key_id: str) -> Path:
        return self.directory / f"{key_id}.pub"

    def create_key(self, key_id: Optional[str] = None) -> KeyHandle:
        try:
            kid = key_id or str(uuid.uuid4())
            private_key = ed25519.Ed25519PrivateKey.generate()
            public_key = private_key.public_key()

            priv_pem = private_key.private_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PrivateFormat.PKCS8,
                encryption_algorithm=serialization.NoEncryption(),
            ).decode()
            pub_pem = public_key.public_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PublicFormat.SubjectPublicKeyInfo,
            ).decode()

            self._priv_path(kid).write_text(priv_pem)
            self._pub_path(kid).write_text(pub_pem)
            return KeyHandle(key_id=kid, public_key_pem=pub_pem, private_key_pem=priv_pem)
        except OSError as e:
            raise KeyGenerationError(f"Failed to generate key {key_id}: {e}") from e

    def get_public_key(self, key_id: str) -> str:
        try:
            return self._pub_path(key_id).read_text()
        except FileNotFoundError:
            raise KeyNotFoundError(f"Key {key_id} not found")
        except OSError as e:
            raise ProviderError(f"Failed to read public key {key_id}: {e}") from e

    def sign(self, key_id: str, payload: bytes) -> bytes:
        try:
            priv_pem = self._priv_path(key_id).read_text().encode()
        except FileNotFoundError:
            raise KeyNotFoundError(f"Key {key_id} not found")
        except OSError as e:
            raise ProviderError(f"Failed to read private key {key_id}: {e}") from e
        
        try:
            private_key = serialization.load_pem_private_key(priv_pem, password=None)
            if not isinstance(private_key, ed25519.Ed25519PrivateKey):
                raise ValueError("Only ed25519 supported")
            return private_key.sign(payload)
        except Exception as e:
             raise ProviderError(f"Signing failed for key {key_id}: {e}") from e
