from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Optional

from pydantic import BaseModel, Field


def _unix_now() -> int:
    return int(datetime.now(timezone.utc).timestamp())


class SignatureEnvelope(BaseModel):
    algorithm: str = Field(default="ed25519")
    key_id: Optional[str] = Field(default=None, description="Identifier for the signing key")
    artifact_digest: str = Field(..., description="SHA256 digest of the artifact")
    issued_at: int = Field(default_factory=_unix_now, description="Unix epoch seconds when signed")
    signature: str = Field(..., description="Base64-encoded signature")

    def canonical_payload(self) -> bytes:
        # Pydantic v2 compatible deterministic JSON dumping
        data = self.model_dump(exclude={"signature"}, mode='json')
        return json.dumps(data, sort_keys=True, separators=(",", ":")).encode()