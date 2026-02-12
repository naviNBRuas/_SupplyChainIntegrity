from __future__ import annotations

import json
from typing import Any, Dict, Optional

from pydantic import BaseModel, Field


class EvidenceBundle(BaseModel):
    artifact_id: str = Field(..., description="Unique artifact identifier (e.g., uri or digest)")
    artifact_digest: Optional[str] = None
    signature_envelope: Optional[Dict[str, Any]] = None
    attestation: Optional[Dict[str, Any]] = None
    sbom: Optional[Dict[str, Any]] = None
    transparency_proof: Optional[Dict[str, Any]] = None
    vulnerabilities: Optional[list[dict]] = None

    def to_json(self) -> str:
        # Use model_dump and json.dumps for strict control over output format if needed,
        # or just model_dump_json() if defaults are acceptable.
        # To match previous behavior (sort_keys=True), we dump to dict then serialize.
        return json.dumps(self.model_dump(), sort_keys=True, separators=(",", ":"))

    @classmethod
    def from_json(cls, raw: str) -> "EvidenceBundle":
        return cls.model_validate_json(raw)
