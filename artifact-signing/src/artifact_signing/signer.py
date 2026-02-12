from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Optional

from .crypto import sign_detached, verify_detached
from .models import SignatureEnvelope


def hash_artifact(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def sign_artifact(artifact: Path, private_key_pem: str, key_id: Optional[str] = None) -> SignatureEnvelope:
    if not artifact.is_file():
        raise FileNotFoundError(f"Artifact not found: {artifact}")
    digest = hash_artifact(artifact)
    envelope = SignatureEnvelope(artifact_digest=digest, key_id=key_id, signature="dummy")
    payload = envelope.canonical_payload()
    signature = sign_detached(payload, private_key_pem)
    envelope.signature = signature
    return envelope


def verify_artifact(envelope: SignatureEnvelope, public_key_pem: str) -> bool:
    payload = envelope.canonical_payload()
    return verify_detached(payload, envelope.signature, public_key_pem)


def save_envelope(envelope: SignatureEnvelope, path: Path) -> None:
    data = envelope.model_dump(mode='json')
    path.write_text(json.dumps(data, sort_keys=True, separators=(",", ":")))


def load_envelope(path: Path) -> SignatureEnvelope:
    return SignatureEnvelope.model_validate_json(path.read_text())


def load_pem(path: Path) -> str:
    return path.read_text()