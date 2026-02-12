from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Dict, List, Optional

from pydantic import BaseModel, Field, field_validator


def _unix_now() -> int:
    return int(datetime.now(timezone.utc).timestamp())


class AttestationMetadata(BaseModel):
    builder_id: str = Field(..., description="Identifier of the builder, e.g., CI job or worker")
    build_type: str = Field(..., description="Type of build, e.g., container-image, binary")
    build_id: Optional[str] = Field(default=None, description="Unique build invocation id")
    materials: List[str] = Field(default_factory=list, description="Inputs/materials used in the build")
    started_at: Optional[int] = Field(default=None, description="Unix epoch seconds when build started")
    finished_at: Optional[int] = Field(default=None, description="Unix epoch seconds when build finished")
    environment: Dict[str, str] = Field(default_factory=dict, description="Key/value environment details")

    @field_validator("started_at", "finished_at")
    @classmethod
    def _validate_ts(cls, v: Optional[int]) -> Optional[int]:
        if v is None:
            return v
        if v < 0:
            raise ValueError("timestamp must be positive")
        return v


class Attestation(BaseModel):
    subject_digest: str = Field(..., description="SHA256 digest of the built artifact")
    metadata: AttestationMetadata
    issued_at: int = Field(default_factory=_unix_now, description="Unix epoch seconds when signed")
    key_id: Optional[str] = Field(default=None, description="Identifier for the signing key")
    signature: Optional[str] = Field(default=None, description="Base64-encoded signature over the canonical payload")

    def canonical_payload(self) -> bytes:
        # Stable, deterministic serialization for signing
        data = self.model_dump(exclude={"signature"}, mode='json')
        return json.dumps(data, sort_keys=True, separators=(",", ":")).encode("utf-8")

    def to_signed_json(self) -> str:
        data = self.model_dump(mode='json')
        return json.dumps(data, sort_keys=True, separators=(",", ":"))

    @classmethod
    def from_json(cls, raw: str) -> "Attestation":
        return cls.model_validate_json(raw)
