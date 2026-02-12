from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field, field_validator


class Rule(BaseModel):
    name: str
    kind: str = Field(..., description="require_signature|require_attestation|require_transparency|deny_vulnerable|require_digest_match")
    params: dict = Field(default_factory=dict)

    @field_validator("kind")
    @classmethod
    def _kind(cls, v: str) -> str:
        allowed = {
            "require_signature",
            "require_attestation",
            "require_transparency",
            "deny_vulnerable",
            "require_digest_match",
        }
        if v not in allowed:
            raise ValueError(f"rule kind must be one of {allowed}")
        return v


class Policy(BaseModel):
    name: str
    version: str = "1"
    rules: List[Rule]


class Decision(BaseModel):
    allow: bool
    reasons: List[str] = Field(default_factory=list)

    @classmethod
    def deny(cls, reason: str) -> "Decision":
        return cls(allow=False, reasons=[reason])

    @classmethod
    def allow_with(cls, reasons: List[str]) -> "Decision":
        return cls(allow=True, reasons=reasons)
