from __future__ import annotations

from pydantic import BaseModel, Field


class KeyHandle(BaseModel):
    key_id: str = Field(..., description="Stable key identifier")
    public_key_pem: str = Field(...)
    private_key_pem: str | None = Field(default=None, description="Optional private key (if exportable)")
    algorithm: str = Field(default="ed25519")
