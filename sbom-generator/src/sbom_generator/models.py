"""
Data models for SBOM representation.

This module defines the internal data structures used to represent SBOMs and Components.
It uses Pydantic for validation and serialization.
"""
from __future__ import annotations

import json
from typing import List, Optional

from pydantic import BaseModel, Field


class Component(BaseModel):
    """Represents a software component (file, package, etc.)."""
    name: str
    version: str = ""
    path: str
    sha256: str


class SBOM(BaseModel):
    """Represents a Software Bill of Materials."""
    format: str = Field(default="custom-json")
    source: Optional[str] = None
    components: List[Component] = Field(default_factory=list)

    def to_json(self) -> str:
        """Serialize SBOM to JSON string."""
        return json.dumps(self.model_dump(), sort_keys=True, separators=(",", ":"))

    @classmethod
    def from_json(cls, raw: str) -> "SBOM":
        """Deserialize SBOM from JSON string."""
        return cls.model_validate_json(raw)
