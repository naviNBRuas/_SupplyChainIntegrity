from __future__ import annotations

import base64
import json
from typing import List

from pydantic import BaseModel, Field


def _b64(data: bytes) -> str:
    return base64.b64encode(data).decode()


def _hb(data: str) -> bytes:
    return base64.b64decode(data.encode())


class LogEntry(BaseModel):
    index: int
    payload: str = Field(..., description="Canonical JSON payload")
    leaf_hash: str = Field(..., description="Base64 SHA256 hash of leaf")


class InclusionProof(BaseModel):
    leaf_index: int
    root_hash: str
    hashes: List[str]  # base64-encoded neighbor hashes

    def to_json(self) -> str:
        return json.dumps(self.model_dump(), sort_keys=True, separators=(",", ":"))

    @classmethod
    def from_json(cls, raw: str) -> "InclusionProof":
        return cls.model_validate_json(raw)

    def neighbor_hashes(self) -> List[bytes]:
        return [_hb(h) for h in self.hashes]

    def root_bytes(self) -> bytes:
        return _hb(self.root_hash)

    def leaf_bytes(self) -> bytes:
        return _hb(self.hashes[0]) if self.hashes else b""
